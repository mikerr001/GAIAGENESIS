#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/tools/aquacrop/src"
CASE="$ROOT/tools/aquacrop/testcase"
trap 'make -C "$SRC" clean >/dev/null 2>&1 || true' EXIT
WORKSPACE="$ROOT/data/workspace"
PACKAGE="$WORKSPACE/aquacrop_projects/upstream_ottawa"

make -C "$SRC" -j2 bin
mkdir -p "$(dirname "$PACKAGE")"
rm -rf "$PACKAGE"
mkdir -p "$PACKAGE"
cp -a "$CASE/." "$PACKAGE/"
rm -f "$PACKAGE/aquacrop"

export GAIAGENESIS_WORKSPACE="$WORKSPACE"
export GAIAGENESIS_AQUACROP_EXECUTABLE="$SRC/aquacrop"
python "$ROOT/scripts/smoke-aquacrop-adapter.py"

count=$(find "$CASE/OUTP_REF" -maxdepth 1 -type f -name '*.OUT' | wc -l)
if [ "$count" -eq 0 ]; then
  echo "No AquaCrop reference outputs found." >&2
  exit 1
fi
for reference in "$CASE"/OUTP_REF/*.OUT; do
  actual="$PACKAGE/OUTP/$(basename "$reference")"
  if [ ! -f "$actual" ]; then
    echo "AquaCrop output missing: $actual" >&2
    exit 1
  fi
  diff -u <(tail -n +2 "$reference") <(tail -n +2 "$actual")
done
echo "AquaCrop v7.3 project adapter and upstream reference-output regression passed."
