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
| One EC2 `t3.micro` (1 GB of memory) | GrantEd uses about 300 MB when busy: API 215, database 60, Caddy 19. Same kind of processor as CI and most laptops, so the tested image is the one that runs | `t4g.micro`: $1.60 a month cheaper, but needs separate ARM images |
| Database on the same server | It's a copy of `research/` and holds nothing about students, so it can be rebuilt from Git in seconds | RDS: costs more than everything else together, to protect data that's already in Git |
| Caddy serves the website | One address for the site and the API, and HTTPS it renews by itself | S3 and CloudFront, as in the blueprint: more parts to set up, for a site this small |
| Images built by GitHub, not on the server | Building the website needs more memory than the server has. The server only downloads what passed the checks | Building on the server |

Measured on 31 Dec with every container on one development machine, while one address sent as much as it's allowed to: a second visitor waited 0.5 seconds at worst, or 1.5 with the API slowed to half speed. The real server is measured on Day 28.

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
- **A domain name:** name.com gives students a free one for a year with the GitHub Student Developer Pack. Check the renewal price first, and turn off automatic renewal. The owner took a `.app`, which was listed at $26.99 a year after the free one. A `.ie` can be about €3 plus VAT for the first year and €20 or more a year after that, and needs proof of a connection to Ireland.

## Security

- **One login, with two-step sign-in,** opens the AWS account. There's no root login, and no access keys are ever made.
- **The containers can't use the server's role.** AWS's address for asking about it is one step too far away for them.
- **One visitor** can send 600 requests of any kind in 10 seconds. Of those, 300 can be to the API, and 100 can have a password. For questions and results it's 50 in 5 seconds. Caddy counts them in memory, and never logs who.
- **Only ports 80 and 443 are open.** There's no SSH port: the server is reached through AWS Session Manager, which needs no open port and no key file.
- **The server's own role** can do two things: be reached by Session Manager, and add files to the one backup bucket. It can't read or delete backups.
- **The bucket** is private, encrypted and keeps old versions.
- **GitHub gets no AWS keys.** The server downloads the public images itself.
- **Secrets** are only the two database passwords, made on the server and never committed. The API has the one that can only read.

## The admin page's password

On the server, use `set_password.sh` (below). This is for running the containers yourself.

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
| `staging`: the real server, until GrantEd opens to students (ADR 0014) | Shown, as a preview | **Everything**, except a health check that only says "ok" |
| `production` | Refuses to start with the preview on | The admin page |

A public address refuses to start as `development`, and a server refuses the database password that's written in `docker-compose.yml`. Opening to students is one change, from `staging` to `production` with the preview off, and it needs the owner's go-ahead (ADR 0006).

## How a new version gets there

1. A pull request merges into `main`, and the end-to-end tests run on containers built from it.
2. If they pass, GitHub stores **those same images**, named after the commit.
3. Every few minutes the server asks GitHub what `main` is (`infrastructure/scripts/deploy.sh`). When the images are there, it downloads and starts them.
4. If the new version doesn't start, the server goes back to the one before and leaves that one alone.

The server asks, so GitHub holds no key to it and no port is open for it. The cost is a delay of a few minutes, and a few seconds without an answer while the containers change over.

`sudo infrastructure/scripts/compose.sh ps` shows what's running, and `… logs api` what it logged.

## Setting it up

About an hour, once. Finish part 1 before you start part 2, because the student pack can take a few days to say yes. **The 6 free months start as soon as you sign up with AWS,** so do parts 2 to 4 close together.

You need an email address, a phone, and a bank card. AWS asks for a card even though the free plan can't charge it.

### 1. The domain (10 minutes)

1. Open the [GitHub Student Developer Pack](https://education.github.com/pack), find name.com, and follow its link.
2. Pick a name. Check what it costs **after** the free year, and only pick one you'd be happy to pay for or let go.
3. Before you finish, check that domain privacy (WHOIS privacy) is on and free. Without it, the owner's name and address could be public.
4. Turn off automatic renewal.
5. Don't buy an SSL certificate, even if the site suggests it. Our server gets one for free.

### 2. The AWS account (15 minutes)

AWS has a new sign-up since 2026, and the owner has an account made with it. Its home page has the buttons **Manage billing**, **Manage team** and **Manage projects**. It has no root login and needs no second user: you sign in with one login of your own, which has admin access to your project.

1. Sign up at [aws.amazon.com](https://aws.amazon.com/free) and choose the **free** plan. **If the screen doesn't say the free plan is free, or says you can be charged, stop and tell Claude what it says.**
2. Open [AWS Settings](https://settings.aws.com), choose **Manage security and sign-in**, and register a device for MFA (a code from an app on your phone). Save a copy of the setup key in your password manager.
3. Check that the address of the AWS home page says `eu-west-1`, which is Ireland. AWS chooses it from your country.
4. Open **CloudShell** and run this. It only reads, and `1` means that the network the server needs is there:

```bash
aws ec2 describe-vpcs --region eu-west-1 --filters Name=is-default,Values=true --query 'length(Vpcs)'
```

**Don't upgrade, and don't activate advanced features.** Advanced features need the paid plan, remove any spending limit, and can't be undone. Don't invite anyone to the team either: every member gets admin access.

An account made the older way has a **root user** instead. It needs MFA on that login, **Activate IAM Access** under **Account** so that another user may make the spending alerts, and an everyday IAM user with `AdministratorAccess`. On that kind, never turn on IAM Identity Center or AWS Organizations: that moves a free account to the paid plan and ends its credits.

### 3. Create the server (5 minutes)

Click the **CloudShell** icon (`>_`) at the top. It's a terminal in the browser, already signed in as you. Paste this:

```bash
git clone https://github.com/rvv-10/GrantEd
```

Then this, with your own domain and email address:

```bash
GrantEd/infrastructure/scripts/create_aws.sh your-domain.example you@example.com
```

It makes everything in the table at the top, and says what each step is for. It ends with an address like `203.0.113.5`. If it stops with a message, fix what it says and run the same line again: it keeps what's already there. If the message isn't clear, send it to Claude.

CloudShell may say that AWS is still verifying the account. On a new one that can take up to two days. Nothing is wrong, so try again later.

### 4. Point the domain at the server (5 minutes)

1. At name.com, open the domain's DNS records. Add an **A** record with an empty host (or `@`) and the address from part 3. Delete any other A record that was already there.
2. Open the email from AWS Notifications and click **Confirm subscription**.

The server installs everything by itself, and gets its HTTPS certificate once the domain points to it. Give it 20 minutes. The first emails may say `granted-busy`: a new server starts slowly, and that one stops by itself.

### 5. Set the password (5 minutes)

Open **CloudShell** again. This opens a terminal on the server:

```bash
aws ssm start-session --region eu-west-1 --target "$(aws ec2 describe-instances --region eu-west-1 --filters Name=tag:Name,Values=granted Name=instance-state-name,Values=running --query 'Reservations[0].Instances[0].InstanceId' --output text)"
```

Wait for a line that ends with `$`, and then:

```bash
sudo /opt/granted/infrastructure/scripts/set_password.sh
```

Open `https://your-domain.example`. The user name is `admin`.

If it isn't there yet, this shows what the server has done so far:

```bash
sudo tail -n 30 /var/log/cloud-init-output.log
```

```bash
sudo journalctl --unit granted-deploy --lines 30 --no-pager
```

### 6. Check the server (2 minutes)

In the same terminal on the server. It makes a backup, tries it, and looks for anything that isn't as it should be. It shows no password, address or answer, so what it says is safe to copy:

```bash
sudo /opt/granted/infrastructure/scripts/check_server.sh
```

Type `exit` to leave the server.

## Backups

The database is copied every night at 03:20 UTC, to the server and to S3, where copies are kept for 30 days. Losing one matters little: it's a copy of `research/`, so a new server rebuilds it from Git by itself.

To check that last night's backup works, without changing anything:

```bash
sudo /opt/granted/infrastructure/scripts/restore.sh /var/lib/granted/last.dump
```

Add `--replace` to use it instead of the database that's running. The old one is kept beside it as `granted_before`. The server can't read S3, so to use an older copy, make a link to it in CloudShell with `aws s3 presign` and download that on the server.

## Updates

| What | When |
| --- | --- |
| GrantEd | Every 5 minutes, if `main` has a new version that passed its tests |
| PostgreSQL 16, Python and Caddy | Every Sunday at 03:40 UTC, after the backup. GitHub builds and tests GrantEd again on Saturday, on the newest of each. The site is away for a few seconds if there's something new, and goes back if it doesn't start |
| Ubuntu | By itself, with a restart at 04:10 UTC if it needs one |

**GitHub stops weekly and daily jobs in a public repository after 60 days without a change to it,** and emails first. That covers this build, the daily check of the official pages and the uptime check. One click in the repository's **Actions** tab turns them back on.

## What tells us something is wrong

| What | How we find out |
| --- | --- |
| Money | An email when a month's use reaches $5, $15 and $25, counted as if there were no credits. $5 and $15 are expected or close to it; $25 isn't |
| The server stops | An email. If AWS's own machine failed, the server moves to another by itself |
| It's too busy | An email when it has used up its spare processor time. It gets slower, and the processor doesn't cost more |
| It sends far too much | An email after half an hour at more than 2 GB every 15 minutes. **This can cost money:** the first 100 GB a month are free, then it's $0.09 a GB. If it isn't real visitors, stop the server in EC2 |
| A new version is broken | The server goes back by itself, with a new copy of the database, because the broken version may have changed the tables. That one is kept as `granted_newer`. `journalctl --unit granted-deploy` says why |
| The website is down while the server runs, isn't locked any more, or its certificate is about to end | GitHub looks (`uptime.yml`) and opens an issue, which it emails. It closes the issue when all is well. Tried on 1 January with a dead address. **It's asked for every half hour, but GitHub starts timed jobs hours late, so an outage may take that long to show.** To see why: `sudo /opt/granted/infrastructure/scripts/check_server.sh` and `… compose.sh logs` on the server |

## Taking it all down

In EC2, terminate the instance and release the Elastic IP address, or the address keeps costing money. Then empty and delete the S3 bucket. The rest costs nothing.

## Steps

- [x] Before the account (29 Dec): a locked preview, the tested images, updates that undo themselves, backup and restore, a request limit, and the script that creates everything. Implemented, and tested on containers and a pretend AWS (`moto`)
- [x] Days 23–25 (1 Jan): the owner did "Setting it up", parts 1 to 5. The site is online, behind its password
- [x] Day 26 (2 Jan): a backup made on the server and copied to S3, and a restore of it tried there (`check_server.sh`)
- [ ] Day 27: an uptime check (built, 1 Jan); updates and one alarm seen working (1 Jan); HTTPS and logs checked on the server (2 Jan). Left: memory kept off the disk, seen on the server; the request limit there; a look at the bill
- [ ] Day 28: the end-to-end tests against the live site

## Sources

Read on 25 and 29 Dec 2026, some only as search results, because AWS's site refuses automatic visits: the AWS price list for `eu-west-1` (EC2, VPC, S3 and Lightsail, and data transfer on 31 Dec), [free plan credits](https://aws.amazon.com/about-aws/whats-new/2025/07/aws-free-tier-credits-month-free-plan/), on 1 Jan 2027 [the new sign-up](https://docs.aws.amazon.com/accounts/latest/reference/sign-in-new.html), [what its free plan allows](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html), [its advanced features](https://docs.aws.amazon.com/accounts/latest/reference/activate-advanced-features.html), [its MFA](https://docs.aws.amazon.com/accounts/latest/reference/register-mfa-devices.html), [what ends the free plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) and [who may see billing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/control-access-billing.html), [Lightsail plans](https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-bundles.html), [T3 processor credits](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances-unlimited-mode-concepts.html), [recovery](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-recover.html), [Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) and [`.ie` prices](https://www.ovhcloud.com/en-ie/domains/tld/ie/). Check the prices again before creating anything.
