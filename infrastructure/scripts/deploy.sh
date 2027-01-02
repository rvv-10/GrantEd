#!/usr/bin/env bash
# Moves the server to the newest version of `main` whose tests passed. systemd runs it every few
# minutes, so the server asks GitHub, and GitHub needs no way into the server.
#
# If the new version doesn't start, it goes back to the one before, and won't try that one again.
# infrastructure/tests/rollback.sh tests that.
set -euo pipefail

REPOSITORY=${GRANTED_REPOSITORY:-/opt/granted}
STATE=${GRANTED_STATE:-/var/lib/granted}
export GRANTED_CONF=${GRANTED_CONF:-/etc/granted.conf}
IMAGES=ghcr.io/rvv-10/granted

start() {
  git checkout --quiet --detach "$1"
  # Waits until the database is ready, the research is loaded and the API answers.
  GRANTED_VERSION=$1 "$REPOSITORY/infrastructure/scripts/compose.sh" \
    up --detach --no-build --remove-orphans
}

# The new version may have changed the tables, and the one before can't read those: it would refuse
# to start. So it gets an empty database, and fills it. Nothing is lost, because the database is only
# a copy of research/ (ADR 0002). If it ever holds more than that, this has to change.
set_database_aside() {
  local compose=$REPOSITORY/infrastructure/scripts/compose.sh
  export GRANTED_VERSION=$1
  "$compose" up --detach --no-build --wait db &&
    "$compose" stop api &&
    "$compose" exec -T db psql --username granted --dbname postgres --quiet \
      --set ON_ERROR_STOP=1 \
      --command 'DROP DATABASE IF EXISTS granted_newer' \
      --command 'ALTER DATABASE granted RENAME TO granted_newer' \
      --command 'CREATE DATABASE granted' < /dev/null
}

# A function, so bash has read all of it before `git checkout` replaces this file.
main() {
  cd "$REPOSITORY"
  mkdir -p "$STATE"
  exec 9> "$STATE/lock"  # not while update_images.sh is replacing the containers
  flock 9
  # Not only after an update: the version before this one may not have known about a file.
  "$REPOSITORY/infrastructure/scripts/install_services.sh" || echo "systemd's files stay as they are."
  local wanted running failed
  wanted=$(git ls-remote origin refs/heads/main | cut -f1)
  running=$(cat "$STATE/running" 2>/dev/null || true)
  failed=$(cat "$STATE/failed" 2>/dev/null || true)
  [[ $wanted =~ ^[0-9a-f]{40}$ ]] || { echo "GitHub didn't answer. Trying again later."; exit 0; }
  if [[ $wanted == "$running" || $wanted == "$failed" ]]; then exit 0; fi

  # GitHub stores the images only once every test has passed, so until then there's nothing to get.
  local image
  for image in api web; do
    docker pull --quiet "$IMAGES-$image:$wanted" || { echo "$wanted isn't ready yet."; exit 0; }
  done
  git fetch --quiet --depth 1 origin "$wanted"

  if start "$wanted"; then
    echo "$wanted" > "$STATE/running"
    docker image prune --all --force > /dev/null  # an old version can be downloaded again
    echo "Now running $wanted."
  else
    echo "$wanted didn't start."
    if [[ -n $running ]]; then
      echo "$wanted" > "$STATE/failed"
      git fetch --quiet --depth 1 origin "$running"
      git checkout --quiet --detach "$running"
      set_database_aside "$running" || echo "The database stays as it is."
      start "$running"
      echo "Back to $running."
    fi  # on a new server there's nothing to go back to, so it keeps trying
    exit 1
  fi
}

main
exit
