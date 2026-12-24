#!/bin/sh
# Replays 20261224_LIE_SCALING_AND_THIRD_PHASE.md. "replay.sh full" adds the exhaustive run on 4 letters.
set -e
cd "$(dirname "$0")"; B=$(mktemp -d); trap 'rm -rf "$B"' EXIT
for f in state_values scaling_audit certify_rates; do g++ -O3 -w -std=c++17 -o "$B/$f" $f.cpp; done
g++ -O2 -w -std=c++17 -o "$B/old" ../partial_function_rate/partial_rate_exact.cpp
X9=0000,0011,0110,1000,1001,1010,1101,1110,1111; F9=100110110; X7=0001,0010,0011,0101,0111,1100,1111; F7=1011001
echo "== scaling theorem on exact tables"
"$B/scaling_audit" 3 2 4 8 300 1 2; "$B/scaling_audit" 4 2 5 6 200 2 3; "$B/scaling_audit" 3 3 4 8 300 3 2; "$B/scaling_audit" 2 5 4 8 200 3 4; "$B/scaling_audit" 3 3 6 6 60 4 2; "$B/scaling_audit" 4 2 7 4 60 5 2
echo "== the two states: residual tables (old program), then the lattice"
"$B/old" multiples 4 2 $X9 $F9 2,1,1,2,2,1,2,1,1 3; "$B/state_values" 58 $X9 $F9 0,0,-1,0 2
"$B/old" multiples 4 2 $X7 $F7 1,2,1,1,1,2,1 4; "$B/state_values" 60 $X7 $F7 0,0,0,-1 2
echo "== three-phase certificates"
python3 three_phase.py nine; python3 three_phase.py seven
echo "== control: a larger claim must fail"
if python3 three_phase.py nine 12/5; then exit 1; fi
if [ "$1" = full ]; then echo "== all partial boolean functions on 4 letters"; "$B/certify_rates" all 28 0 1 > "$B/all"; tail -4 "$B/all"; fi
