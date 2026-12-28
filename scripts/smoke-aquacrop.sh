#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/tools/aquacrop/src"
CASE="$ROOT/tools/aquacrop/testcase"

make -C "$SRC" -j2 bin
cp "$SRC/aquacrop" "$CASE/aquacrop"
(
  cd "$CASE"
  ./aquacrop
  count=$(find OUTP_REF -maxdepth 1 -type f -name '*.OUT' | wc -l)
  if [ "$count" -eq 0 ]; then
    echo "No AquaCrop reference outputs found." >&2
    exit 1
  fi
  for reference in OUTP_REF/*.OUT; do
    actual="OUTP/$(basename "$reference")"
    if [ ! -f "$actual" ]; then
      echo "AquaCrop output missing: $actual" >&2
      exit 1
    fi
    diff -u <(tail -n +2 "$reference") <(tail -n +2 "$actual")
  done
)
rm -f "$CASE/aquacrop"
echo "AquaCrop v7.3 compiled execution and reference-output regression passed."
