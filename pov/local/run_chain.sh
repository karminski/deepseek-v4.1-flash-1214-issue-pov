#!/usr/bin/env bash
# Run several probe passes back to back, one release per pass (models are too big to load two at once).
# Usage: setsid nohup bash code/pov/local/run_chain.sh 1214:r7,prof,z 1017:r1,r2,r7,r6,r3,r4,r5 > logs/chain.log 2>&1 < /dev/null &
set -u
ROOT=/hc550x10rz2-01/tmp/ds-can-pov
cd "$ROOT/code"
for spec in "$@"; do
  VER="${spec%%:*}"
  EXP="${spec#*:}"
  OTHER=$([ "$VER" = 1214 ] && echo 1017 || echo 1214)
  echo "[$(date '+%F %T')] start probe $VER exp=$EXP"
  numactl --interleave=all "$ROOT/.venv/bin/python" -u -m pov.local.probe --version "$VER" \
    --shards "$ROOT/weights/DeepSeek-V4.1-Flash-$VER" --other-shards "$ROOT/weights/DeepSeek-V4.1-Flash-$OTHER" \
    --exp "$EXP" --out "$ROOT/code/results/r" --threads 52 > "$ROOT/logs/probe_${VER}_$(date +%m%d%H%M).log" 2>&1
  rc=$?
  echo "[$(date '+%F %T')] probe $VER exit=$rc"
done
echo "[$(date '+%F %T')] chain done"
