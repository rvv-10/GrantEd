#!/usr/bin/env bash
# Tests that a bad update is undone, even one that has already changed the database. It runs the real
# deploy.sh twice against a made-up GitHub: once with the images `docker compose build` made, then
# with a version that changes the tables and fails. Then it does the same for the weekly update of
# the images. CI runs it (.github/workflows/e2e.yml).
#
# It starts GrantEd's containers on this computer and removes them and their database at the end.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
work=$(mktemp -d)
export GRANTED_REPOSITORY=$work/server GRANTED_STATE=$work/state GRANTED_CONF=$work/granted.conf
export GRANTED_BIND=127.0.0.1: GIT_CONFIG_GLOBAL=$work/gitconfig GRANTED_SYSTEMD=$work/systemd
export real_docker; real_docker=$(command -v docker)

finish() {
  "$GRANTED_REPOSITORY/infrastructure/scripts/compose.sh" down --volumes > /dev/null 2>&1 || true
  rm -r "$work"
}
trap finish EXIT

cat > "$GRANTED_CONF" << CONF
GRANTED_ENVIRONMENT=staging
GRANTED_PREVIEW_VERIFIED=true
GRANTED_SITE_ADDRESS=localhost
GRANTED_DB_PASSWORD=made-up-for-this-test
GRANTED_DB_READER_PASSWORD=also-made-up
CONF
git config --global user.name test
git config --global user.email test@example.com

# The images are already here, so there's nothing to download, and nothing here may be cleaned up.
# For `pull db api web`, PostgreSQL is really downloaded, and the API is the one that rebuild() made.
mkdir "$work/bin"
cat > "$work/bin/docker" << 'STUB'
#!/usr/bin/env bash
case "$1 ${2:-}" in "pull "* | "image prune") exit 0 ;; esac
if [[ " $* " == *" pull "*" db api web " ]]; then
  "$real_docker" tag granted-api-rebuilt "ghcr.io/rvv-10/granted-api:$good"
  set -- "${@:1:$#-2}"
fi
exec "$real_docker" "$@"
STUB
printf '#!/usr/bin/env bash\necho "$*" >> "%s"\n' "$work/reloads" > "$work/bin/systemctl"
chmod +x "$work/bin/docker" "$work/bin/systemctl"
export PATH=$work/bin:$PATH

version() {  # makes a new commit on the made-up GitHub, and prints its id
  git -C "$work/github" commit --quiet --allow-empty --message "$1"
  git -C "$work/github" rev-parse HEAD
}
images() {  # VERSION API-IMAGE
  docker tag "$2" "ghcr.io/rvv-10/granted-api:$1"
  docker tag granted-web "ghcr.io/rvv-10/granted-web:$1"
}
sql() {
  "$GRANTED_REPOSITORY/infrastructure/scripts/compose.sh" exec -T db \
    psql --username granted --dbname "$1" --no-align --tuples-only --command "$2" < /dev/null
}
expect() { [[ $2 == "$3" ]] || { echo "$1: expected $3, got $2"; exit 1; }; echo "$1: $2"; }

mkdir "$work/github"
cp -R "$here/../../docker-compose.yml" "$here/../../infrastructure" "$work/github"
git -C "$work/github" init --quiet --initial-branch main
git -C "$work/github" add .
good=$(version good)
export good
images "$good" granted-api
git clone --quiet "$work/github" "$GRANTED_REPOSITORY"
"$GRANTED_REPOSITORY/infrastructure/scripts/deploy.sh"
expect 'Running' "$(cat "$GRANTED_STATE/running")" "$good"
before=$(sql granted 'SELECT version_num FROM alembic_version')
schemes=$(sql granted 'SELECT count(*) FROM schemes')

bad=$(version bad)
docker build --quiet --tag granted-api-bad - << BUILD > /dev/null
FROM granted-api
USER root
RUN printf '%s\n' 'from alembic import op' 'revision = "9999"' 'down_revision = "$before"' \
  'def upgrade(): op.execute("ALTER TABLE schemes RENAME TO renamed")' \
  > alembic/versions/9999_break.py && echo 'raise SystemExit(1)' > scripts/load_research.py
USER nobody
BUILD
images "$bad" granted-api-bad
echo changed >> "$GRANTED_SYSTEMD/granted-deploy.timer"  # so it has to be put right
if "$GRANTED_REPOSITORY/infrastructure/scripts/deploy.sh"; then echo 'A bad update passed.'; exit 1; fi

expect 'Times systemd was told' "$(cat "$work/reloads")" $'daemon-reload\ndaemon-reload'
expect 'Files systemd has' "$(diff --recursive "$here/../systemd" "$GRANTED_SYSTEMD")" ''
expect 'Running' "$(cat "$GRANTED_STATE/running")" "$good"
expect 'Refused' "$(cat "$GRANTED_STATE/failed")" "$bad"
expect 'Set aside' "$(sql granted_newer 'SELECT version_num FROM alembic_version')" 9999
expect 'Tables' "$(sql granted 'SELECT version_num FROM alembic_version')" "$before"
expect 'Schemes' "$(sql granted 'SELECT count(*) FROM schemes')" "$schemes"
curl --insecure --fail --silent --show-error --retry 20 --retry-all-errors --retry-delay 1 \
  https://localhost/api/v1/health
echo

# The weekly update: the same version, built again. The second build is broken.
rebuild() {  # NAME, and a line for the Dockerfile
  printf '%s\n' 'FROM granted-api' "LABEL build=$1" 'USER root' "${2:-}" 'USER nobody' |
    docker build --quiet --tag granted-api-rebuilt - > /dev/null
}
built() {
  docker inspect --format '{{.Config.Labels.build}}' "$("$GRANTED_REPOSITORY/infrastructure/scripts/compose.sh" ps --quiet api)"
}
rebuild newer
"$GRANTED_REPOSITORY/infrastructure/scripts/update_images.sh"
expect 'Build' "$(built)" newer
expect 'Schemes' "$(sql granted 'SELECT count(*) FROM schemes')" "$schemes"

rebuild broken "RUN echo 'raise SystemExit(1)' > scripts/load_research.py"
if "$GRANTED_REPOSITORY/infrastructure/scripts/update_images.sh"; then
  echo 'A broken build passed.'
  exit 1
fi
expect 'Build' "$(built)" newer
curl --insecure --fail --silent --show-error --retry 20 --retry-all-errors --retry-delay 1 \
  https://localhost/api/v1/health
echo
