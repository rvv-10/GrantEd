# Deployment

**Status:** chosen by the owner on 29 Dec 2026. The server's files are written and tested on a development machine. Nothing has been created on AWS. This becomes the runbook as each step is done (ADR 0003).

## The plan

One small server in Dublin (`eu-west-1`) runs the same containers as a laptop and CI (`docker-compose.yml`).

```
Browser → HTTPS → EC2 server [ Caddy → API → PostgreSQL ] → nightly backup → S3
                                ↑
              images stored by GitHub Actions, after the tests pass
```

| Choice | Why | Instead of |
| --- | --- | --- |
| One EC2 `t3.micro` (1 GB of memory) | GrantEd uses about 170 MB: API 89, database 60, Caddy 18. Same kind of processor as CI and most laptops, so the tested image is the one that runs | `t4g.micro`: $1.60 a month cheaper, but needs separate ARM images |
| Database on the same server | It's a copy of `research/` and holds nothing about students, so it can be rebuilt from Git in seconds | RDS: costs more than everything else together, to protect data that's already in Git |
| Caddy serves the website | One address for the site and the API, and HTTPS it renews by itself | S3 and CloudFront, as in the blueprint: more parts to set up, for a site this small |
| Images built by GitHub, not on the server | Building the website needs more memory than the server has. The server only downloads what passed the checks | Building on the server |

Measured on 25 Dec with every container on one development machine: 57 full assessments a second, 20 at a time. The real server is smaller, so this is measured again on Day 28.

## What it costs

AWS prices for Ireland, read from AWS's own price list on 25 Dec 2026. In US dollars, before VAT.

| Item | A month |
| --- | --- |
| `t3.micro`, always on ($0.0114 an hour) | $8.32 |
| Public IPv4 address ($0.005 an hour) | $3.65 |
| 20 GB disk ($0.088 a GB) | $1.76 |
| Backups in S3 | a few cents |
| **Total** | **about $14** |

- **The first 6 months cost nothing.** The owner has never had an AWS account, so a new one gets $100 in credits, and 6 months of this is about $82. AWS says its free plan can't charge at all.
- **Then the free plan ends,** and the account closes unless it's upgraded. Credits that are left carry over to a paid account, probably until month 12. Up to $100 more can be earned by trying five services.
- **Before month 6, choose:** upgrade, or move the same containers to Lightsail (below), or stop.
- **Cheaper:** Lightsail, AWS's simpler server, is $7 a month for the same memory with the address and disk included. It leaves out much of what this week is meant to teach: roles, security groups and networks.
- **A domain name:** name.com gives students a free one for a year with the GitHub Student Developer Pack. Check the renewal price first, and turn off automatic renewal. A `.ie` instead costs roughly €15 for the first year and €23 a year after that, plus VAT, and needs proof of a connection to Ireland.

## Security

- **The root login is used once,** to turn on two-step sign-in and make an everyday admin user. It never gets access keys.
- **Only ports 80 and 443 are open.** There's no SSH port: the server is reached through AWS Session Manager, which needs no open port and no key file.
- **The server's own role** can do two things: be reached by Session Manager, and add files to the one backup bucket. It can't read or delete backups.
- **The bucket** is private, encrypted and keeps old versions.
- **GitHub gets no AWS keys.** The server downloads the public images itself.
- **Secrets** are only the database password, made on the server and never committed.

## The admin page's password

`/admin` is locked until you set a password. Choose a long one and type it when this asks. It prints a scrambled version (a hash), which can't be turned back:

```bash
docker run --rm -it caddy:2.11-alpine caddy hash-password --algorithm bcrypt --bcrypt-cost 10
```

Set `GRANTED_ADMIN_PASSWORD_HASH` to what it prints, inside **single quotes** because it has `$` signs in it, and start the containers. The user name is `admin`. The usual cost of 14 would let a stranger tie up a small server just by guessing.

Without containers (`npm run dev`), there's no Caddy, so the page opens with no password on your own computer. **Anywhere else, it needs a lock of its own.** If GrantEd is ever hosted without Caddy, this has to be solved first.

## The three environments

`GRANTED_ENVIRONMENT` decides what the app may show and what Caddy locks. An unknown one stops both.

| | Unpublished schemes | What needs the password |
| --- | --- | --- |
| `development` | Shown, as a preview | The admin page |
| `staging`: the real server before launch | Shown, as a preview | **Everything**, except a health check that only says "ok" |
| `production` | Refuses to start with the preview on | The admin page |

A public address refuses to start as `development`, and a server refuses the database password that's written in `docker-compose.yml`. Launching is one change, from `staging` to `production` with the preview off, and it needs the owner's go-ahead (ADR 0006).

## How a new version gets there

1. A pull request merges into `main`, and the end-to-end tests run on containers built from it.
2. If they pass, GitHub stores **those same images**, named after the commit.
3. Every few minutes the server asks GitHub what `main` is (`infrastructure/scripts/deploy.sh`). When the images are there, it downloads and starts them.
4. If the new version doesn't start, the server goes back to the one before and leaves that one alone.

The server asks, so GitHub holds no key to it and no port is open for it. The cost is a delay of a few minutes, and a few seconds without an answer while the containers change over.

`sudo infrastructure/scripts/compose.sh ps` shows what's running, and `… logs api` what it logged.

## Steps

- [x] Before the account: a locked preview, the server's settings, storing the tested images, and updates that undo themselves (29 Dec)
- [ ] Day 23: account, two-step sign-in, budget alerts at $5, $15 and $25, role, bucket, security group and server
- [ ] Day 24: start the containers; check the API and its logs
- [ ] Day 25: domain name and HTTPS; the website, behind its password
- [ ] Day 26: nightly backup, and a restore that's been tried
- [ ] Day 27: monitoring, log limits, automatic security updates, a look at the bill
- [ ] Day 28: the end-to-end tests against the live site

## Sources

Read on 25 Dec 2026: the AWS price list for `eu-west-1` (EC2, VPC, S3 and Lightsail), [free plan credits](https://aws.amazon.com/about-aws/whats-new/2025/07/aws-free-tier-credits-month-free-plan/), [Lightsail plans](https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-bundles.html), [Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) and [`.ie` prices](https://www.ovhcloud.com/en-ie/domains/tld/ie/). Check the prices again before creating anything.
