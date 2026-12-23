#!/usr/bin/env bash
# Deterministic replay; prints the receipt to stdout.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
for f in margin_policy_dp exhaustive_small_codes cube_adversary; do
  g++ -std=c++20 -O3 -o "$tmp/$f" "$here/$f.cpp"; echo "== $f"; "$tmp/$f"; done
echo "== negative control (minimum distance 2 must fail)"
if "$tmp/exhaustive_small_codes" distance2 > "$tmp/neg"; then echo "NEGATIVE CONTROL PASSED UNEXPECTEDLY"; exit 1; else tail -1 "$tmp/neg"; fi
echo "== graph_rivals"; python3 -I "$here/graph_rivals.py"
