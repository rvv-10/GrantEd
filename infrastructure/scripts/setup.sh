#!/usr/bin/env bash
# Turns a new Ubuntu server into the GrantEd server. It runs by itself the first time the server
# starts (create_aws.sh asks for that). Running it again is safe: it keeps the passwords.
#
#   setup.sh DOMAIN BACKUP_BUCKET
set -euo pipefail
domain=$1 bucket=$2
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export DEBIAN_FRONTEND=noninteractive

# Spare memory on disk, for the moments when an update runs beside the site. The containers that see
# students' answers may not use it (docker-compose.yml).
if [[ ! -f /swapfile ]]; then
  fallocate --length 1G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
  swapon /swapfile
fi

# Never save a copy of a crashed program's memory: it could hold an answer. Ubuntu's crash reporter
# changes this setting when it starts and stops, so it's stopped first, for good.
systemctl stop apport.service || true  # it may not be there
systemctl mask apport.service
echo 'kernel.core_pattern=|/bin/false' > /etc/sysctl.d/60-granted.conf
sysctl --load=/etc/sysctl.d/60-granted.conf

# A new server may still be installing its own updates, so wait for that instead of failing.
until apt-get update; do sleep 10; done
apt-get -o DPkg::Lock::Timeout=600 install --yes docker.io docker-compose-v2 git unattended-upgrades
snap wait system seed.loaded
snap install aws-cli --classic
snap list amazon-ssm-agent > /dev/null || snap install amazon-ssm-agent --classic  # Session Manager

# Security updates install themselves. If one needs a restart, it happens at night.
cat > /etc/apt/apt.conf.d/60granted << 'CONF'
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-Time "04:10";
CONF

# The database passwords are made here and never leave the server. Only root can read this file.
if [[ ! -f /etc/granted.conf ]]; then
  (
    umask 077
    cat > /etc/granted.conf << CONF
GRANTED_ENVIRONMENT=staging
GRANTED_PREVIEW_VERIFIED=true
GRANTED_SITE_ADDRESS=$domain
GRANTED_BACKUP_BUCKET=$bucket
GRANTED_DB_PASSWORD=$(openssl rand -hex 24)
GRANTED_DB_READER_PASSWORD=$(openssl rand -hex 24)
CONF
  )
fi

# A new version every few minutes, if there is one, a backup every night, and security
# fixes for the images every week.
install --mode=644 "$here"/../systemd/granted-* /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now docker granted-deploy.timer granted-backup.timer granted-images.timer
