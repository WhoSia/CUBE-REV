#!/usr/bin/env bash
# About 40 seconds. g++, Python 3 with numpy and scipy, 16 MB of residual states.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
g++ -std=c++20 -O3 -o "$tmp/x" "$here/exact_costs.cpp"; "$tmp/x" 2 20 > "$tmp/2"; "$tmp/x" 3 6 > "$tmp/3"; "$tmp/x" 4 0 > "$tmp/4"
cat "$tmp/2" "$tmp/3"; python3 -I "$here/slopes.py" 2 "$tmp/2" 3 "$tmp/3" 4 "$tmp/4"; python3 -I "$here/partial_counterexample.py"
