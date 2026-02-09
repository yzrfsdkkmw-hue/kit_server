#!/usr/bin/env bash
set -euo pipefail

# Quick launcher for KIT Server.
# Usage:
#   KIT_MODEL_DIR=/path/to/local/model ./run.sh
# Optional:
#   PORT=8000 HOST=0.0.0.0 ./run.sh

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if [[ -z "${KIT_MODEL_DIR:-}" ]]; then
  echo "❌ KIT_MODEL_DIR is not set."
  echo "   Example: KIT_MODEL_DIR=/path/to/local/model ./run.sh"
  exit 1
fi

if [[ ! -d "$KIT_MODEL_DIR" ]]; then
  echo "❌ KIT_MODEL_DIR does not point to an existing directory: $KIT_MODEL_DIR"
  exit 1
fi

if [[ ! -d ".venv" ]]; then
  python -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Model runtime deps used in model/loader.py
python -m pip install transformers torch

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"

exec uvicorn server:app --host "$HOST" --port "$PORT" --reload
