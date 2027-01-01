#!/usr/bin/env bash
# Looks at the real server from the inside, for what the tests on GitHub can't see there. It makes a
# backup and tries it, and changes nothing else. It prints no password, address or answer, so what it
# says is safe to copy to somebody.
#
#   check_server.sh                on the server, with sudo
#   check_server.sh --containers   only what doesn't need the real server. CI runs this
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
state=${GRANTED_STATE:-/var/lib/granted}
conf=${GRANTED_CONF:-/etc/granted.conf}
only_containers=${1:-}
passed=0 problems=0

check() {  # check "what should be true" command...
  local what=$1; shift
  if "$@" < /dev/null > /dev/null 2>&1; then
    echo "  ok       $what"; passed=$((passed + 1))
  else
    echo "  PROBLEM  $what"; problems=$((problems + 1))
  fi
}
compose() { "$here/compose.sh" "$@"; }
inside() { compose exec -T "$@"; }

healthy() { [[ $(docker inspect --format '{{.State.Status}} {{.State.OOMKilled}} {{.RestartCount}}' \
  "$(compose ps --quiet "$1")") == 'running false 0' ]]; }
memory_only() { [[ $(inside "$1" cat /sys/fs/cgroup/memory.swap.max) == 0 &&
  $(inside "$1" sh -c 'ulimit -c') == 0 ]]; }

# No row matches, so even if this were allowed it would delete nothing.
refuses_changes() {
  local said
  said=$(inside api python -c 'import os, psycopg
psycopg.connect(os.environ["GRANTED_DATABASE_URL"].replace("+psycopg", "")).execute("DELETE FROM evidence WHERE false")' 2>&1)
  [[ $said == *'permission denied for table evidence'* ]]
}

# A made-up answer that no student would give, sent straight to the API. Then it's searched for.
marker=765432  # the amounts are 7654321 and 7654322
send_marker() {
  inside api python -c 'import sys, urllib.request
body = b"{\"household_income_eur\": {\"low\": %s1, \"high\": %s2}}" % ((sys.argv[1].encode(),) * 2)
urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8000/api/v1/eligibility/evaluate",
    body, {"Content-Type": "application/json"}), timeout=20)' "$marker"
}
logs() { compose logs --no-color --no-log-prefix 2>&1; }
logged() { logs | grep --count evaluate; }  # so the next two look at the right thing
# Without --quiet: that stops reading at the first match, which breaks the pipe and looks like "none".
no_answer_in_logs() { ! logs | grep --fixed-strings "$marker"; }
no_answer_in_database() {
  local dump
  dump=$(inside db pg_dump --username granted granted) && [[ $dump == *'COPY public.schemes '* ]] &&
    [[ $dump != *"$marker"* ]]
}

# Any address but our own: this computer's, and the API container's when Caddy couldn't reach it.
# Let's Encrypt's are left out too: it visits to check the certificate, and Caddy logs that by itself.
addresses() {
  logs | grep --invert-match 'served key authentication' |
    grep --extended-regexp '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b|\b([0-9a-f]{1,4}:){4,}' |
    sed --regexp-extended 's/dial tcp [0-9.]+:8000//g; s/\b(127\.[0-9]+\.[0-9]+\.[0-9]+|0\.0\.0\.0)\b//g' |
    grep --extended-regexp '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b|\b([0-9a-f]{1,4}:){4,}'
}
no_addresses() { [[ -z $(addresses) ]]; }

echo "The containers"
for name in db api web; do check "$name is running, and has never crashed" healthy "$name"; done
for name in api web; do check "$name can't write its memory to disk" memory_only "$name"; done
check "the API can't change the database" refuses_changes

echo "Privacy"
check "a marked answer got a reply" send_marker
check "the request is in the log" logged
check "the answer isn't in any log" no_answer_in_logs
check "the answer isn't in the database" no_answer_in_database
check "no visitor's address is in any log" no_addresses
if ! no_addresses; then  # only the kind of message, so nobody's address is shown here either
  addresses | grep --only-matching '"msg":"[^"]*"' | sort | uniq --count | head -5
fi

echo "Backup"
if [[ $only_containers == --containers ]]; then
  check "a backup can be made" "$here/backup.sh"
else
  check "a backup can be made, and copied to S3" systemctl start granted-backup.service
fi
check "the backup can be restored" "$here/restore.sh" "$state/last.dump"

if [[ $only_containers != --containers ]]; then
  site=$(sed -n 's/^GRANTED_SITE_ADDRESS=//p' "$conf")
  answers() { [[ $(curl --silent --max-time 20 --output /dev/null --write-out '%{http_code}' "$2") == "$1" ]]; }
  no_crash_copies() { [[ $(cat /proc/sys/kernel/core_pattern) == '|/bin/false' ]]; }
  roomy() { [[ $(df --output=pcent / | tail -1 | tr -dc 0-9) -lt 80 ]]; }

  echo "The server"
  check "it's the locked version" grep --quiet '^GRANTED_ENVIRONMENT=staging$' "$conf"
  check "http:// is sent to https://" answers 308 "http://$site/"
  check "without the password, the site is closed" answers 401 "https://$site/"
  check "crashed programs leave no copy of their memory" no_crash_copies
  for timer in deploy backup images; do
    check "the timer granted-$timer is on" systemctl --quiet is-active "granted-$timer.timer"
  done
  check "the last update didn't fail" test ! -s "$state/failed"
  check "a fifth of the disk or more is free" roomy
  echo "  version $(cut --characters 1-7 "$state/running"), $(free --mebi | awk '/^Mem/ {print $7}') MB of memory available"
fi

echo
if [[ $problems == 0 ]]; then
  echo "All $passed checks passed."
else
  echo "$problems of $((passed + problems)) checks found a problem."
  exit 1
fi
