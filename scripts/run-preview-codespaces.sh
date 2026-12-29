#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
python -c 'import sys; assert (3,12) <= sys.version_info[:2] < (3,14), "GAIAGENESIS requires Python >=3.12,<3.14"'
python -m pip install -e .
echo "Starting GAIAGENESIS on port 8765 for private Codespaces port forwarding."
echo "Keep port 8765 private; the preview server does not provide authentication."
exec gaiagenesis serve --host 0.0.0.0 --port 8765
