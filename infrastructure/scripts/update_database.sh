#!/usr/bin/env bash
# Moves to the newest PostgreSQL 16, for its security fixes. systemd runs it every week, after the
# backup. Docker keeps the copy it has until it's told to look for a newer one.
#
# If there's a newer one, the site can't answer for a few seconds. If not, nothing happens. The data
# is in a volume, so it stays. PostgreSQL 17 would need more than this, so the 16 is fixed.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

exec 9> "${GRANTED_STATE:-/var/lib/granted}/lock"  # not while deploy.sh is starting a version
flock 9
"$here/compose.sh" pull --quiet db
"$here/compose.sh" up --detach --no-build --no-deps --wait db
docker image prune --force > /dev/null  # the copy it replaced
"$here/compose.sh" exec -T db postgres --version < /dev/null
