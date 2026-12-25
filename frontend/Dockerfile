# The website: built with Node, then served by Caddy. Only the second stage is kept, so the final
# image holds the built files and no Node, no source code and no npm packages.
# Build it from the repository root:  docker compose build
FROM node:24-alpine AS build
WORKDIR /website
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM caddy:2.11-alpine
COPY infrastructure/caddy/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /website/dist /srv
