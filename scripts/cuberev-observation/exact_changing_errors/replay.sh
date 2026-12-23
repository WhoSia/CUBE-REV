#!/usr/bin/env bash
# Deterministic replay (about 90 s; g++, Node, Python 3); prints the receipt to stdout.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
for f in switch_policy_dp exhaustive_switch_codes cube_switch_runs three_errors; do
  g++ -std=c++20 -O3 -o "$tmp/$f" "$here/$f.cpp"; echo "== $f"; "$tmp/$f"; done
echo "== finish re-evaluated after each read, instead of latched"; "$tmp/exhaustive_switch_codes" reevaluate > "$tmp/re"; "$tmp/exhaustive_switch_codes" > "$tmp/la"; tail -1 "$tmp/re"
echo "codes whose worst case differs: $(diff <(sed 's/ main.*//' "$tmp/la") <(sed 's/ main.*//' "$tmp/re") | grep -c '^<' || true)"
for c in distance2 shorttail; do echo "== negative control $c (must fail)"
  if "$tmp/exhaustive_switch_codes" "$c" > "$tmp/neg"; then echo "NEGATIVE CONTROL PASSED UNEXPECTEDLY"; exit 1; else tail -1 "$tmp/neg"; fi; done
echo "== fixed_schedule"; python3 -I "$here/fixed_schedule.py"
echo "== closing_graphs"; node "$here/closing_graphs.mjs"
