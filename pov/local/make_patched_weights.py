"""Write a router-bias-patched copy of a checkpoint without touching the original files.

The new directory symlinks every original file except the shards holding a patched bias; those are copied
and the bias values are overwritten in the copy only. The original shards' SHA-256 are checked before and
after, and the patched values are read back from the copy.

Usage:
  python -m pov.local.make_patched_weights --src weights/DeepSeek-V4.1-Flash-1214 \
      --dst weights/DeepSeek-V4.1-Flash-1214-biasfix --patch 20:180:-0.05
"""

import argparse
import hashlib
import json
import os
import pathlib
import shutil

import torch

from pov.local.cpu_model import ST_DTYPES, read_header, read_tensor
from pov.local.probe import parse_patch


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--patch", required=True, help="layer:expert:delta[,...], added to ffn.gate.bias")
    a = ap.parse_args()
    src, dst = pathlib.Path(a.src).resolve(), pathlib.Path(a.dst).resolve()
    if dst.exists():
        raise SystemExit(f"{dst} already exists; refusing to overwrite")
    patch = parse_patch(a.patch)
    wmap = json.loads((src / "model.safetensors.index.json").read_text())["weight_map"]
    targets = {}  # shard -> [(tensor name, expert, delta)]
    for layer, per_expert in patch.items():
        names = [k for k in wmap if k.removeprefix("model.").replace("mlp", "ffn") in
                 (f"layers.{layer}.ffn.gate.bias", f"layers.{layer}.ffn.gate.e_score_correction_bias")]
        assert len(names) == 1, f"layer {layer}: bias tensor not unique: {names}"
        for e, d in per_expert.items():
            targets.setdefault(wmap[names[0]], []).append((names[0], e, d))

    before = {s: sha256(src / s) for s in targets}
    dst.mkdir(parents=True)
    for p in src.iterdir():
        if p.name.startswith("."):
            continue
        if p.name in targets:
            shutil.copyfile(p, dst / p.name)
            os.chmod(dst / p.name, 0o644)
        else:
            os.symlink(p, dst / p.name)

    log = []
    for shard, edits in targets.items():
        header, start = read_header(str(dst / shard))
        with open(dst / shard, "r+b") as f:
            for name, e, d in edits:
                info = header[name]
                bias = read_tensor(f, start, info)
                old = float(bias[e])
                bias[e] = old + d
                elem = bias.element_size()
                assert ST_DTYPES[info["dtype"]] == bias.dtype
                f.seek(start + info["data_offsets"][0] + e * elem)
                f.write(bias[e:e + 1].contiguous().view(torch.uint8).numpy().tobytes())
                log.append({"shard": shard, "tensor": name, "expert": e, "old": old, "new": old + d})
        header, start = read_header(str(dst / shard))
        with open(dst / shard, "rb") as f:
            for rec in (r for r in log if r["shard"] == shard):
                got = float(read_tensor(f, start, header[rec["tensor"]])[rec["expert"]])
                assert abs(got - rec["new"]) < 1e-2 * max(1.0, abs(rec["new"])), (rec, got)
                rec["readback"] = got

    after = {s: sha256(src / s) for s in targets}
    assert before == after, "original shard changed!"
    (dst / "PATCH.json").write_text(json.dumps({"src": str(src), "patch": a.patch, "edits": log,
                                                "original_sha256": before}, indent=1))
    print(json.dumps(log, indent=1))
    print(f"originals unchanged (sha256 verified); patched copy at {dst}")


if __name__ == "__main__":
    main()
