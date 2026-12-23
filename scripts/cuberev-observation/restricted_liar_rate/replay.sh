#!/usr/bin/env bash
# Deterministic replay (about 11 minutes; g++, Python 3 with numpy and scipy).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
g++ -std=c++20 -O3 -o "$tmp/ex" "$here/exhaustive_families.cpp"; g++ -std=c++20 -O3 -o "$tmp/rnd" "$here/random_families.cpp"
"$tmp/ex" 3 24 9 > "$tmp/m3"; "$tmp/ex" 4 24 20 > "$tmp/m4"; "$tmp/rnd" 5 12 120 1 > "$tmp/m5"; "$tmp/rnd" 6 6 25 2 > "$tmp/m6"
echo "== 3 hypotheses, all antichain families up to symmetry, e<=24"; python3 -I "$here/rate_lp.py" 3 "$tmp/m3" 12
echo "== 4 hypotheses, all antichain families up to symmetry, e<=24"; python3 -I "$here/rate_lp.py" 4 "$tmp/m4" 12
echo "== 5 hypotheses, 120 random families, e<=12"; python3 -I "$here/rate_lp.py" 5 "$tmp/m5" 6
echo "== 6 hypotheses, 25 random families, e<=6"; python3 -I "$here/rate_lp.py" 6 "$tmp/m6" 2
echo "== value function: D - f over sampled states, 11 of the 42 families with 4 hypotheses, e<=14 (about 3 minutes)"
g++ -std=c++20 -O3 -o "$tmp/st" "$here/sample_states.cpp"; "$tmp/ex" 4 14 20 | "$tmp/st" 4 14 > "$tmp/s4"; python3 -I "$here/value_function.py" "$tmp/s4" 4 14
echo "== bounded potential F of the theorem, exact rationals; refutation of D <= f"
python3 -I "$here/refute_strong_form.py"; python3 -I "$here/bounded_potential.py" 3 24 "$tmp/m3" 1 400
"$tmp/ex" 4 12 20 > "$tmp/m4s"; python3 -I "$here/bounded_potential.py" 4 12 "$tmp/m4s" 1 100
