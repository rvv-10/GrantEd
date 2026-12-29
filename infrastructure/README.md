# Infrastructure

Deployment files for one EC2 instance running Docker Compose. **Being filled in Week 4.** The Caddyfile is done (Day 22).

```
infrastructure/
├── caddy/      # Caddyfile: HTTPS (Let's Encrypt), reverse proxy to the API, static frontend, size limit, security headers, password on /admin
├── compose.server.yml   # what's different on the server: stored images, ports 80 and 443, small logs
└── scripts/    # deploy.sh (updates the server, and undoes a bad update), compose.sh (docker compose with the server's settings). To come: backup.sh (nightly pg_dump → S3), restore.sh (tested restore)
```

`docker-compose.yml` lives at the repository root so `docker compose up` works from there.

Terraform is **not** here in v1.0 (ADR 0003). It arrives in v1.1 as `infrastructure/terraform/`, once the manual deployment in `docs/deployment.md` has been run successfully.
