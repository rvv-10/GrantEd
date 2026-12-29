#!/usr/bin/env bash
# Copies the database to S3. systemd runs it every night.
#
# The database can also be rebuilt from research/ in seconds, so this is a second way back, not the
# only one. It holds nothing about students.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
state=${GRANTED_STATE:-/var/lib/granted}
conf=${GRANTED_CONF:-/etc/granted.conf}
bucket=$(sed -n 's/^GRANTED_BACKUP_BUCKET=//p' "$conf")

"$here/compose.sh" exec -T db pg_dump --username granted --format custom granted > "$state/new.dump"
# Reads the file back, so a broken backup is noticed today and not on the day it's needed.
contents=$("$here/compose.sh" exec -T db pg_restore --list < "$state/new.dump")
[[ $contents == *'TABLE DATA public schemes '* ]] || { echo "The backup is empty."; exit 1; }
mv "$state/new.dump" "$state/last.dump"

if [[ -n $bucket ]]; then
  aws s3 cp --only-show-errors "$state/last.dump" "s3://$bucket/granted-$(date --utc +%F).dump"
  echo "Copied to $bucket."
fi
