# Infrastructure

Deployment files for one EC2 instance running Docker Compose. How to use them is in `docs/deployment.md`.

```
infrastructure/
├── compose.server.yml     # what's different on the server: stored images, ports 80 and 443, small logs
├── caddy/Caddyfile        # HTTPS, the website, /api, the password, size and request limits, security headers
├── systemd/               # when the server updates itself (every 5 minutes) and backs up (every night)
└── scripts/
    ├── create_aws.sh      # once, in AWS's own terminal: the server, firewall, role, bucket and alerts
    ├── setup.sh           # runs by itself on the new server: Docker, updates, passwords, timers
    ├── deploy.sh          # moves to the newest tested version, and undoes a bad one
    ├── set_password.sh    # the password for the preview and the admin page
    ├── backup.sh          # copies the database to S3
    ├── restore.sh         # tries a backup, or puts it in place
    └── compose.sh         # docker compose with the server's settings
```

`docker-compose.yml` lives at the repository root so `docker compose up` works from there.

Terraform is **not** here in v1.0 (ADR 0003). It arrives in v1.1 as `infrastructure/terraform/`, once the manual deployment in `docs/deployment.md` has been run successfully.
