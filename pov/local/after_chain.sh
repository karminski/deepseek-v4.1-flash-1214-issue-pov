#!/usr/bin/env bash
# Wait for a running chain log to report "chain done", then start another chain.
# Usage: setsid nohup bash code/pov/local/after_chain.sh logs/chain2.log 1214:r9,r10 > logs/chain3.log 2>&1 < /dev/null &
set -u
ROOT=/hc550x10rz2-01/tmp/ds-can-pov
WAIT_LOG="$1"
shift
until grep -q "chain done" "$ROOT/$WAIT_LOG" 2>/dev/null; do sleep 30; done
exec bash "$ROOT/code/pov/local/run_chain.sh" "$@"
