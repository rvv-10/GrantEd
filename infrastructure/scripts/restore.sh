#!/usr/bin/env bash
# Tries a backup, and can put it in place.
#
#   restore.sh FILE             restores it beside the real database and counts what's in both
#   restore.sh FILE --replace   does the same, then uses it instead of the real one
set -euo pipefail
file=$1 replace=${2:-}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

sql() { "$here/compose.sh" exec -T db psql --username granted --dbname "$1" --quiet --no-align \
  --tuples-only --set ON_ERROR_STOP=1 --command "$2" < /dev/null; }

count() {
  local table
  for table in schemes scheme_versions eligibility_rules amount_schedule evidence sources; do
    echo "$table $(sql "$1" "SELECT count(*) FROM $table")"
  done
}

sql postgres 'DROP DATABASE IF EXISTS granted_restored'
sql postgres 'CREATE DATABASE granted_restored'
"$here/compose.sh" exec -T db \
  pg_restore --username granted --dbname granted_restored --exit-on-error < "$file"

echo "In the backup, then in the database now:"
paste <(count granted_restored) <(count granted)
[[ $(sql granted_restored 'SELECT count(*) FROM schemes') -gt 0 ]] || { echo "It's empty."; exit 1; }

if [[ $replace == --replace ]]; then
  "$here/compose.sh" stop api
  sql postgres 'DROP DATABASE IF EXISTS granted_before'
  sql postgres 'ALTER DATABASE granted RENAME TO granted_before'
  sql postgres 'ALTER DATABASE granted_restored RENAME TO granted'
  "$here/compose.sh" start api
  echo "The backup is in place. The old database is kept as granted_before."
else
  sql postgres 'DROP DATABASE granted_restored'
  echo "The backup works. Nothing was changed."
fi
