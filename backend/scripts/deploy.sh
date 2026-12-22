#!/usr/bin/env bash
# Deploy built image / files to a remote host (DEV or PROD).
# Never run this against production from CI without the prod workflow gate.
#
# Required env:
#   DEPLOY_HOST, DEPLOY_USER, DEPLOY_PATH
#   APP_ENV=dev|prod
# Optional:
#   SSH_KEY_PATH (default: ~/.ssh/id_rsa)
#   IMAGE_TAG (default: latest)

set -euo pipefail

APP_ENV="${APP_ENV:-dev}"
DEPLOY_HOST="${DEPLOY_HOST:?DEPLOY_HOST required}"
DEPLOY_USER="${DEPLOY_USER:?DEPLOY_USER required}"
DEPLOY_PATH="${DEPLOY_PATH:-/opt/epaper-backend}"
SSH_KEY_PATH="${SSH_KEY_PATH:-$HOME/.ssh/id_rsa}"
IMAGE_TAG="${IMAGE_TAG:-$APP_ENV}"

if [[ "$APP_ENV" == "prod" ]]; then
  echo "=== PRODUCTION deploy requested ==="
  echo "This script refuses automatic prod deploy from CI unless CONFIRM_PROD=yes"
  if [[ "${CONFIRM_PROD:-}" != "yes" ]]; then
    echo "Set CONFIRM_PROD=yes to continue. Aborting."
    exit 1
  fi
fi

echo "Deploying APP_ENV=$APP_ENV → ${DEPLOY_USER}@${DEPLOY_HOST}:${DEPLOY_PATH} tag=$IMAGE_TAG"

SSH=(ssh -i "$SSH_KEY_PATH" -o StrictHostKeyChecking=accept-new "${DEPLOY_USER}@${DEPLOY_HOST}")
SCP=(scp -i "$SSH_KEY_PATH" -o StrictHostKeyChecking=accept-new)

# Example: copy compose + env template, pull/restart
"${SSH[@]}" "mkdir -p ${DEPLOY_PATH}"
"${SCP[@]}" docker-compose.yml "${DEPLOY_USER}@${DEPLOY_HOST}:${DEPLOY_PATH}/"
"${SCP[@]}" -r deploy "${DEPLOY_USER}@${DEPLOY_HOST}:${DEPLOY_PATH}/" 2>/dev/null || true

"${SSH[@]}" bash -s <<EOF
set -euo pipefail
cd ${DEPLOY_PATH}
export APP_ENV=${APP_ENV}
# Expect .env already present on the server (never copied from CI with secrets)
if [[ ! -f .env ]]; then
  echo "ERROR: ${DEPLOY_PATH}/.env missing on server. Create it from .env.example first."
  exit 1
fi
# Prefer image from registry if IMAGE is set, else local rebuild
if [[ -n "${IMAGE:-}" ]]; then
  docker pull "${IMAGE}:${IMAGE_TAG}"
  docker tag "${IMAGE}:${IMAGE_TAG}" epaper-api:current
else
  docker compose build api
fi
docker compose up -d api
docker compose ps
curl -sf http://127.0.0.1:8000/api/health || echo "WARN: health check failed locally on server"
EOF

echo "Deploy finished for APP_ENV=$APP_ENV"
