#!/usr/bin/env bash
# Looks at the site from outside, as a visitor without the password. It prints what's wrong, in
# Markdown, and nothing if all is well. GitHub runs it every half hour (.github/workflows/uptime.yml).
#
#   check_site.sh https://the-site.example
set -euo pipefail
site=$1
tries=${TRIES:-8} pause=${PAUSE:-30}  # an update or a restart at night may take a few minutes

ask() { curl --silent --max-time 20 --output /dev/null --write-out '%{http_code}' "$site$1" || true; }

for ((try = 1; ; try++)); do
  status=$(ask /api/v1/health)
  [[ $status != 200 ]] || break
  if [[ $try -ge $tries ]]; then
    [[ $status != 000 ]] || status="nothing at all"
    echo "- **The site is down.** Its health check should answer 200, and gave: $status"
    exit 0  # the other checks would only repeat it
  fi
  sleep "$pause"
done

# The preview shows schemes that nobody has published, so it has to stay locked (ADR 0014). If
# GrantEd opens to students, this has to change.
for page in / /schemes /api/v1/schemes /api/v1/admin/review; do
  status=$(ask "$page")
  [[ $status == 401 ]] || echo "- **\`$page\` isn't locked.** It should answer 401, and gave: $status"
done

# Caddy gets a new certificate about 30 days before the old one ends. So with less than 14 left,
# it has been failing for two weeks.
ends=$(curl --silent --max-time 20 --output /dev/null --write-out '%{certs}' "$site/api/v1/health" |
  sed --quiet 's/^Expire date: *//p' | head -1)
days=$((($(date --date "$ends" +%s) - $(date +%s)) / 86400))
[[ $days -ge 14 ]] || echo "- **The certificate ends in $days days,** and hasn't been renewed."
