"""Per-expert weight magnitudes for selected MoE layers, both releases.

R7 found a chain of routed experts whose outputs are ~100x larger than their peers at collapse positions.
This checks whether those experts' weights are outliers within their layer, and whether they changed
between 1017 and 1214.

Usage: python -m pov.local.expert_stats --root /path/weights --layers 19,20,21,22 --suspects 20:180,21:320,22:121
"""

import argparse
import json
import pathlib
import statistics

import torch

from pov.local import kernel_cpu
from pov.local.cpu_model import map_name, read_header, read_tensor

MATS = ("w1", "w2", "w3")


class Shards:
    """Reads tensors by their model-side name (after cpu_model.map_name)."""

    def __init__(self, d: pathlib.Path):
        self.d = d
        wmap = json.loads((d / "model.safetensors.index.json").read_text())["weight_map"]
        self.src = {map_name(k): (k, shard) for k, shard in wmap.items() if map_name(k)}
        self.headers = {}

    def get(self, name: str) -> torch.Tensor:
        src, shard = self.src[name]
        if shard not in self.headers:
            self.headers[shard] = read_header(str(self.d / shard))
        header, start = self.headers[shard]
        with open(self.d / shard, "rb") as f:
            return read_tensor(f, start, header[src])

    def expert(self, layer: int, e, mat: str) -> torch.Tensor:
        sub = f"experts.{e}" if e != "shared" else "shared_experts"
        w = self.get(f"layers.{layer}.ffn.{sub}.{mat}.weight")
        s = self.get(f"layers.{layer}.ffn.{sub}.{mat}.scale").float()
        if w.element_size() == 1 and w.dtype != torch.float8_e4m3fn:  # packed fp4, one scale per 32 values
            return kernel_cpu.dequant_fp4(w.view(torch.uint8), s)
        ob, ib = w.size(0) // s.size(0), w.size(1) // s.size(1)
        return (w.float().unflatten(0, (-1, ob)).unflatten(-1, (-1, ib)) * s[:, None, :, None]).flatten(2, 3).flatten(0, 1)


def sigma_max(w: torch.Tensor, iters: int = 30) -> float:
    v = torch.randn(w.size(1), generator=torch.Generator().manual_seed(0))
    for _ in range(iters):
        v = w.T @ (w @ v)
        v /= v.norm()
    return float((w @ v).norm())


def layer_stats(shards: dict, layer: int, n_experts: int) -> dict:
    """{version: {expert: stats}}; also the relative w2 change between releases per expert."""
    out = {v: {} for v in shards}
    for e in list(range(n_experts)) + ["shared"]:
        w2 = {}
        for v, sh in shards.items():
            mats = {m: sh.expert(layer, e, m) for m in MATS}
            st = {m: {"fro": float(t.norm()), "absmax": float(t.abs().max())} for m, t in mats.items()}
            # largest singular value of the down projection: how far a bounded activation can be amplified
            st["w2_sigma"] = sigma_max(mats["w2"])
            out[v][e] = st
            w2[v] = mats["w2"]
        out["1214"][e]["w2_rel_change"] = float((w2["1214"] - w2["1017"]).norm() / w2["1017"].norm().clamp_min(1e-9))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--layers", default="19,20,21,22")
    ap.add_argument("--suspects", default="20:180,21:320,22:121")
    ap.add_argument("--experts", type=int, default=384)
    ap.add_argument("--out", default="results/r/expert_stats.json")
    a = ap.parse_args()
    torch.set_num_threads(16)
    root = pathlib.Path(a.root)
    shards = {v: Shards(root / f"DeepSeek-V4.1-Flash-{v}") for v in ("1017", "1214")}
    suspects = {int(l): int(e) for l, e in (s.split(":") for s in a.suspects.split(","))}
    res = {}
    for layer in map(int, a.layers.split(",")):
        res[layer] = layer_stats(shards, layer, a.experts)
        for v in ("1017", "1214"):
            st = res[layer][v]
            routed = [st[e] for e in range(a.experts)]
            for key in ("w2_sigma",):
                vals = [r[key] for r in routed]
                med = statistics.median(vals)
                top = sorted(range(a.experts), key=lambda e: -routed[e][key])[:5]
                print(f"L{layer} {v} {key}: median={med:.2f} max={max(vals):.2f} | top5 "
                      + ", ".join(f"E{e}={routed[e][key]:.2f}(x{routed[e][key] / med:.1f})" for e in top), flush=True)
            for m in MATS:
                vals = [r[m]["fro"] for r in routed]
                med = statistics.median(vals)
                top = sorted(range(a.experts), key=lambda e: -routed[e][m]["fro"])[:3]
                print(f"L{layer} {v} {m}.fro: median={med:.2f} | top3 "
                      + ", ".join(f"E{e}={routed[e][m]['fro']:.2f}(x{routed[e][m]['fro'] / med:.1f})" for e in top),
                      flush=True)
            sh_ = st["shared"]
            print(f"L{layer} {v} shared: w2_sigma={sh_['w2_sigma']:.2f} " +
                  " ".join(f"{m}.fro={sh_[m]['fro']:.2f}" for m in MATS), flush=True)
        if layer in suspects:
            e = suspects[layer]
            for v in ("1017", "1214"):
                s = res[layer][v][e]
                print(f"  SUSPECT L{layer} E{e} {v}: w2_sigma={s['w2_sigma']:.2f} "
                      + " ".join(f"{m}.fro={s[m]['fro']:.2f} {m}.absmax={s[m]['absmax']:.2f}" for m in MATS), flush=True)
        diffs = [res[layer]["1214"][ee]["w2_rel_change"] for ee in range(a.experts)]
        med = statistics.median(diffs)
        top = sorted(range(a.experts), key=lambda x: -diffs[x])[:5]
        e = suspects.get(layer)
        print(f"  L{layer} w2 relative change 1017->1214: median={med:.4f}"
              + (f" suspect E{e}={diffs[e]:.4f}" if e is not None else "") + " | top5 "
              + ", ".join(f"E{x}={diffs[x]:.4f}" for x in top), flush=True)
    pathlib.Path(a.out).write_text(json.dumps({str(k): v for k, v in res.items()}, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
