#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

PORT="${PORT:-8787}"
HOST="${HOST:-0.0.0.0}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Brak python3. Uruchom najpierw ./instaluj.sh"
  exit 1
fi

export HOST PORT
exec python3 app.py
