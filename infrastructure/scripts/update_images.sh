#!/usr/bin/env bash
# Downloads newer copies of the images that are running, for their security fixes. systemd runs it
# every week, after the backup.
#
# - PostgreSQL 16 gets its own. Its data is in a volume, so it stays. 17 would need more than this.
# - GitHub builds GrantEd's again every week, on the newest Python and Caddy, even when nothing in
#   GrantEd changed (.github/workflows/e2e.yml). It's the same commit, so deploy.sh doesn't notice.
#
# If there's something newer, the site can't answer for a few seconds. If the newer GrantEd doesn't
# start, the copy from before is put back.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
state=${GRANTED_STATE:-/var/lib/granted}
images=ghcr.io/rvv-10/granted

exec 9> "$state/lock"  # not while deploy.sh is starting a version
flock 9
version=$(cat "$state/running")
api=$(docker image inspect --format '{{.Id}}' "$images-api:$version")
web=$(docker image inspect --format '{{.Id}}' "$images-web:$version")

"$here/compose.sh" pull --quiet db api web
if ! "$here/compose.sh" up --detach --no-build; then
  echo "The newer images didn't start."
  docker tag "$api" "$images-api:$version"
  docker tag "$web" "$images-web:$version"
  "$here/compose.sh" up --detach --no-build
  echo "Back to the ones from before."
  exit 1
fi
docker image prune --force > /dev/null  # the copies it replaced
"$here/compose.sh" exec -T db postgres --version < /dev/null
