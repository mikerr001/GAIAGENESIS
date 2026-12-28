#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
"$PYTHON" -c 'import sys; assert (3,12) <= sys.version_info[:2] < (3,14), "GAIAGENESIS requires Python >=3.12,<3.14"' || {
  echo "Use Python 3.12 or 3.13. Python 3.14 is not supported by this release." >&2
  exit 1
}
if [ ! -x .venv/bin/python ]; then "$PYTHON" -m venv .venv; fi
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e .
.venv/bin/gaiagenesis serve
