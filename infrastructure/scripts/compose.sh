#!/usr/bin/env bash
# `docker compose` with the server's files and settings. For example:  sudo compose.sh ps
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
STATE=${GRANTED_STATE:-/var/lib/granted}
export GRANTED_VERSION=${GRANTED_VERSION:-$(cat "$STATE/running")}
exec docker compose --env-file "${GRANTED_CONF:-/etc/granted.conf}" \
  --file docker-compose.yml --file infrastructure/compose.server.yml "$@"
