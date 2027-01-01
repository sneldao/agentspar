#!/usr/bin/env bash
set -euo pipefail

cd "${1:-/opt/agentspar}"

python3 -m pip install --upgrade pip
python3 -m pip install -e . pytest==9.2.0 httpx==0.29.0
python3 -m playwright install chromium

if [ "$(id -u)" = "0" ] && command -v apt-get >/dev/null 2>&1; then
  apt-get update
  DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    libnss3 libnspr4 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 \
    libatspi2.0-0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 \
    libgbm1 libdrm2 libxkbcommon0 libasound2 libcups2 libpango-1.0-0 libcairo2 fonts-liberation
  rm -rf /var/lib/apt/lists/*
fi

python3 - <<'PY'
import fastapi, playwright, google.genai
print('agentspar setup ok')
PY
