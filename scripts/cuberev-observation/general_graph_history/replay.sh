#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bin=$(mktemp); result=$(mktemp); trap 'rm -f "$bin" "$result"' EXIT
c++ -std=c++20 -O3 -Wall -Wextra -Werror audit.cpp -o "$bin"
"$bin" > "$result"
python3 history_check.py >> "$result"
diff -u receipt.txt "$result"
echo PASS
