#!/usr/bin/env bash
# Self-test for make_patched_weights on a tiny fake checkpoint (Linux; needs symlinks).
set -eu
ROOT=/hc550x10rz2-01/tmp/ds-can-pov
PY="$ROOT/.venv/bin/python"
T=$(mktemp -d)
cd "$ROOT/code"
"$PY" - "$T" <<'EOF'
import json, sys, torch
from safetensors.torch import save_file
d = sys.argv[1] + "/src"
import os; os.makedirs(d)
b = "model.layers.20.mlp.gate.e_score_correction_bias"
save_file({b: torch.arange(384, dtype=torch.float32) / 100, "model.layers.20.mlp.gate.weight": torch.ones(4, 4)}, d + "/a.safetensors")
save_file({"x": torch.zeros(3)}, d + "/b.safetensors")
json.dump({"weight_map": {b: "a.safetensors", "model.layers.20.mlp.gate.weight": "a.safetensors", "x": "b.safetensors"}},
          open(d + "/model.safetensors.index.json", "w"))
EOF
chmod a-w "$T"/src/*
"$PY" -m pov.local.make_patched_weights --src "$T/src" --dst "$T/dst" --patch 20:180:-0.5 | tail -1
"$PY" - "$T" <<'EOF'
import os, sys
from safetensors.torch import load_file
t = sys.argv[1]
k = "model.layers.20.mlp.gate.e_score_correction_bias"
a, b = load_file(t + "/src/a.safetensors")[k], load_file(t + "/dst/a.safetensors")[k]
assert abs(float(a[180]) - 1.8) < 1e-6 and abs(float(b[180]) - 1.3) < 1e-6
assert int(((a - b) != 0).sum()) == 1
assert os.path.islink(t + "/dst/b.safetensors") and not os.path.islink(t + "/dst/a.safetensors")
print("patched-weights selftest ok: src[180]=%.3f dst[180]=%.3f, only one value differs" % (a[180], b[180]))
EOF
chmod -R u+w "$T"; rm -rf "$T"
