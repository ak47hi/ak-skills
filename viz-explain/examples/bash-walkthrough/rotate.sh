#!/usr/bin/env bash
# Rotates a log: app.log becomes app.log.1, older copies shift up, and only KEEP copies stay.
set -euo pipefail

rotate() {
  local log=$1 keep=$2
  [ -s "$log" ] || { echo "nothing to rotate"; return 0; }
  rm -f "$log.$keep"
  local i
  for ((i = keep - 1; i >= 1; i--)); do
    if [ -f "$log.$i" ]; then
      mv "$log.$i" "$log.$((i + 1))"
    fi
  done
  mv "$log" "$log.1"
  : > "$log"
  echo "rotated $log, kept $keep"
}

rotate "${1:-app.log}" "${2:-3}"
