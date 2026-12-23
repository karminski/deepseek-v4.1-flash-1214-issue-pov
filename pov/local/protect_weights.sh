#!/usr/bin/env bash
# Make the downloaded checkpoints read-only and record checksums of the shards a patch could touch.
# Usage: bash code/pov/local/protect_weights.sh
set -eu
ROOT=/hc550x10rz2-01/tmp/ds-can-pov
for v in 1017 1214; do
  d="$ROOT/weights/DeepSeek-V4.1-Flash-$v"
  chmod a-w "$d"/*.safetensors "$d"/*.json
  chmod a-w "$d"
  echo "$v read-only: $(find "$d" -maxdepth 1 -name '*.safetensors' -perm /222 | wc -l) writable shards left"
done
cd "$ROOT/code"
"$ROOT/.venv/bin/python" - <<'EOF'
import json, pathlib
root = pathlib.Path("/hc550x10rz2-01/tmp/ds-can-pov/weights")
for v in ("1017", "1214"):
    wm = json.loads((root / f"DeepSeek-V4.1-Flash-{v}/model.safetensors.index.json").read_text())["weight_map"]
    for L in (20, 21, 22):
        for k, s in wm.items():
            if f"layers.{L}." in k and ("e_score_correction_bias" in k or k.endswith("gate.bias")):
                print(v, L, k, s)
EOF
