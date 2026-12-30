# The website: built with Node, then served by Caddy. Only the last stage is kept, so the final
# image holds the built files and no Node, no source code and no npm packages.
# Build it from the repository root:  docker compose build
FROM node:24-alpine AS build
WORKDIR /website
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Caddy has no request limit of its own, so this adds one: github.com/mholt/caddy-ratelimit, by
# Caddy's author. The end of its version is the exact commit.
FROM caddy:2.11-builder-alpine AS caddy
RUN xcaddy build --with github.com/mholt/caddy-ratelimit@v0.1.1-0.20260612195517-5625512f24f6

FROM caddy:2.11-alpine
# Links the image to the repository on GitHub.
LABEL org.opencontainers.image.source=https://github.com/rvv-10/GrantEd
COPY --from=caddy /usr/bin/caddy /usr/bin/caddy
COPY infrastructure/caddy/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /website/dist /srv
