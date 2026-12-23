#!/usr/bin/env bash
# Wait until every shard of a release is downloaded, then run the local probes on it.
# Usage: setsid nohup bash code/pov/local/run_when_ready.sh 1214 r1,r2,r6,r3,r4,r5 > logs/probe_1214.log 2>&1 < /dev/null &
set -u
VER="$1"
EXP="${2:-r1,r2,r6,r3,r4,r5}"
ROOT=/hc550x10rz2-01/tmp/ds-can-pov
DIR="$ROOT/weights/DeepSeek-V4.1-Flash-$VER"
OTHER=$([ "$VER" = 1214 ] && echo 1017 || echo 1214)
OTHER_DIR="$ROOT/weights/DeepSeek-V4.1-Flash-$OTHER"

while true; do
  done_n=$(grep -o 'DONE model-[0-9]*-of-00048' "$DIR/.download.log" 2>/dev/null | sort -u | wc -l)
  echo "[$(date '+%H:%M:%S')] $VER shards done: $done_n/48"
  [ "$done_n" -ge 48 ] && break
  sleep 120
done

OTHER_ARG=()
other_n=$(grep -o 'DONE model-[0-9]*-of-00048' "$OTHER_DIR/.download.log" 2>/dev/null | sort -u | wc -l)
[ "$other_n" -ge 48 ] && OTHER_ARG=(--other-shards "$OTHER_DIR")

cd "$ROOT/code"
echo "[$(date '+%H:%M:%S')] start probe $VER exp=$EXP other=${OTHER_ARG[*]:-range}"
exec numactl --interleave=all "$ROOT/.venv/bin/python" -u -m pov.local.probe --version "$VER" --shards "$DIR" "${OTHER_ARG[@]}" \
  --exp "$EXP" --out "$ROOT/code/results/r" --threads 52
