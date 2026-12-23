#!/usr/bin/env bash
# About 2 minutes, g++ only. Compare with receipt.txt.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
g++ -std=c++20 -O3 -o "$tmp/r" "$here/partial_rate_exact.cpp"; r="$tmp/r"
A="1001,1111,0100,0011,1010 10010"; B="1000,1111,0101,1100,1001 01100"
echo "== two functions with rate above FC+1"; "$r" one 4 2 14 $A; "$r" one 4 2 14 $B
echo "== identification of three unit words"; "$r" one 3 2 12 100,010,001 012
echo "== offset +1"; "$r" one 4 2 4 0110,0111,0100,1111,1000,1100,1011,1010 01101010
echo "== every state"; "$r" states 4 2 6 $A; "$r" states 4 2 6 $B
echo "== all partial boolean functions on 3 letters"; "$r" all
echo "== random partial functions"; "$r" rand 3 3 6 9 150 5 3; "$r" rand 5 2 6 9 150 6 2; "$r" rand 4 3 7 6 80 7 2
echo "== a word where a mixed answer beats both pure answers"; "$r" mixed
