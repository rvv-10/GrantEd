#!/usr/bin/env bash
# Gives systemd our files if they're new or changed: the timers, and the rule that keeps containers'
# memory off the disk. setup.sh runs it on a new server, and deploy.sh every few minutes after that.
set -euo pipefail
from=$(cd "$(dirname "${BASH_SOURCE[0]}")/../systemd" && pwd)
to=${GRANTED_SYSTEMD:-/etc/systemd/system}

changed=()
while read -r file; do
  cmp --silent "$from/$file" "$to/$file" || changed+=("$file")
done < <(cd "$from" && find . -type f | sort)
[[ ${#changed[@]} -gt 0 ]] || exit 0

for file in "${changed[@]}"; do
  install -D --mode=644 "$from/$file" "$to/$file"
done
systemctl daemon-reload
echo "systemd has ${#changed[@]} new or changed files."
