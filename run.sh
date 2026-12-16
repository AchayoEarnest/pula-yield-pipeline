#!/usr/bin/env bash
# One command: ./run.sh   (needs data/raw/crop_production.csv, see README)
set -euo pipefail
cd "$(dirname "$0")"

# The pinned libraries have ready-made installs for Python 3.12 (3.14 does not yet).
for candidate in python3.12 python3.13 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then PY="$candidate"; break; fi
done
echo "Using $($PY --version)"

if [ ! -d .venv ]; then "$PY" -m venv .venv; fi
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --quiet --default-timeout=120 --only-binary=:all: -r requirements.txt

python -m pytest -q
python -m src.pipeline
