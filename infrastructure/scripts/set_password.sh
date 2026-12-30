#!/usr/bin/env bash
# Asks for the site's password and starts using it. Before launch it opens the whole site, and
# afterwards only /admin. The user name is "admin". Only a scrambled copy (a hash) is kept.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
state=${GRANTED_STATE:-/var/lib/granted}
conf=${GRANTED_CONF:-/etc/granted.conf}

[[ -f $state/running ]] || { echo "GrantEd isn't running yet. Try again in a few minutes."; exit 1; }

read -rsp 'New password (at least 14 characters): ' password; echo
read -rsp 'The same again: ' again; echo
[[ $password == "$again" ]] || { echo "They're different. Nothing was changed."; exit 1; }
[[ ${#password} -ge 14 ]] || { echo "That's too short. Nothing was changed."; exit 1; }

# From standard input, so it's never on a command line, where other programs could see it. The
# usual cost of 14 would let a stranger tie up a small server just by guessing.
hash=$(printf %s "$password" | docker run --rm --interactive \
  "ghcr.io/rvv-10/granted-web:$(cat "$state/running")" \
  caddy hash-password --algorithm bcrypt --bcrypt-cost 10)
[[ $hash =~ ^.2a.10.[./A-Za-z0-9]{53}$ ]] || { echo "That didn't work. Nothing was changed."; exit 1; }

umask 077
{ grep --invert-match '^GRANTED_ADMIN_PASSWORD_HASH=' "$conf"
  echo "GRANTED_ADMIN_PASSWORD_HASH='$hash'"  # the quotes matter: it has $ signs in it
} > "$conf.new"
mv "$conf.new" "$conf"
"$here/compose.sh" up --detach --no-build web
echo "Done. The user name is admin."
