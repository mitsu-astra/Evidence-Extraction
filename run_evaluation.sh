#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"

cd -- "$ROOT_DIR"
exec "$PYTHON" scripts/evaluation/execute_tier3_reevaluation.py
