#!/bin/sh
# Hook entry point (see docs/AUTOMATION_SECURITY.md). Runs guard.py. If guard.py itself is broken (crash, syntax
# error, internal error, no python3), it falls back to guard.known_good.py, so the guard can still be repaired.
# A real block (exit 2 with a rule message) is never retried. Every unclear outcome exits 2 (fail closed).
dir=$(dirname "$0")
mode=$1
input=$(cat) || exit 2
run() { printf '%s' "$input" | python3 -I "$1" "$mode" 2>&1; }

out=$(run "$dir/guard.py"); rc=$?
if [ "$rc" -eq 0 ]; then exit 0; fi
if [ "$rc" -eq 2 ]; then
  case $out in
    *"internal error, failing closed"*) ;;
    *) printf '%s\n' "$out" >&2; exit 2 ;;
  esac
fi

kg="$dir/guard.known_good.py"
if [ ! -f "$kg" ]; then
  printf '[guard.sh] guard.py is broken (exit %s) and %s is missing; failing closed.\n%s\n' "$rc" "$kg" "$out" >&2
  exit 2
fi
out2=$(run "$kg"); rc2=$?
if [ "$rc2" -eq 0 ]; then
  printf '{"systemMessage": "guard.py is broken; guard.known_good.py checked this call instead. Repair guard.py and run its --selftest."}\n'
  exit 0
fi
printf '[guard.sh] guard.py is broken (exit %s: %s). Known-good guard (exit %s): %s\n' "$rc" "$out" "$rc2" "$out2" >&2
exit 2
