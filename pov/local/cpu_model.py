"""Run the official DeepSeek-V4.1 inference/model.py on CPU.

- `kernel` is replaced by pov.local.kernel_cpu before model.py is imported (official files untouched).
- Weights are copied straight from the HF/ModelScope shards into the model (no convert.py pass),
  applying convert.py's renames for mp=1: self_attn->attn, mlp->ffn, weight_scale_inv->scale,
  e_score_correction_bias->bias, wo_a dequantized, routed experts viewed as packed fp4.
- MTP/DSpark and vision are disabled (not needed for next-token logits on text).
- Activations run in fp32 (default dtype); bf16 checkpoint tensors are upcast on load.
"""

import contextlib
import importlib
import json
import os
import pathlib
import struct
import sys
import time
from types import SimpleNamespace

import torch
import torch.nn.functional as F

ST_DTYPES = {
    "F8_E4M3": torch.float8_e4m3fn, "F8_E8M0": torch.float8_e8m0fnu, "BF16": torch.bfloat16,
    "F16": torch.float16, "F32": torch.float32, "I8": torch.int8, "U8": torch.uint8, "I64": torch.int64,
    "I32": torch.int32,
}


def import_official(official_inference_dir: str):
    """Import the release's model.py with the CPU kernel shim registered as `kernel`."""
    from pov.local import kernel_cpu
    sys.modules["kernel"] = kernel_cpu
    if official_inference_dir not in sys.path:
        sys.path.insert(0, official_inference_dir)
    for name in ("model", "engram", "vision", "image_processor"):
        sys.modules.pop(name, None)
    return importlib.import_module("model")


def read_header(path: str) -> tuple[dict, int]:
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(n))
    header.pop("__metadata__", None)
    return header, 8 + n


def read_into(f, offset: int, dst: torch.Tensor, chunk: int = 1 << 30) -> None:
    """Read raw bytes from an open file directly into a contiguous tensor's storage."""
    buf = dst.view(-1).view(torch.uint8).numpy()
    mv = memoryview(buf)
    f.seek(offset)
    pos = 0
    while pos < len(mv):
        n = f.readinto(mv[pos: pos + chunk])
        if not n:
            raise IOError(f"unexpected EOF at {offset + pos}")
        pos += n


def read_tensor(f, data_start: int, info: dict) -> torch.Tensor:
    a, b = info["data_offsets"]
    t = torch.empty(info["shape"], dtype=ST_DTYPES[info["dtype"]])
    if b > a:
        read_into(f, data_start + a, t)
    return t


def map_name(source_name: str) -> str | None:
    name = source_name.removeprefix("model.")
    if name.startswith(("mtp.", "vision.", "aligner.")) or name.startswith("image_"):
        return None
    if name.endswith(".bias_vl"):  # image-span routing bias; text-only model has no such parameter
        return None
    name = name.replace("self_attn", "attn")
    name = name.replace("mlp", "ffn")
    name = name.replace("weight_scale_inv", "scale")
    name = name.replace("e_score_correction_bias", "bias")
    return name


def build_model(official: pathlib.Path, max_seq_len: int = 1024):
    """official: weights/official/<ver> (inference/, tokenizer.json)."""
    from pov.weights.s2_hash import TokenizerShim

    model_mod = import_official(str(official / "inference"))
    cfg = json.loads((official / "inference" / "config.json").read_text())
    cfg.update(max_batch_size=1, max_seq_len=max_seq_len, dspark_block_size=0, vision_n_layers=0)
    known = set(model_mod.ModelArgs.__dataclass_fields__)
    args = model_mod.ModelArgs(**{k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k in known})
    tok = TokenizerShim(official / "tokenizer.json")
    torch.set_default_dtype(torch.float32)
    with torch.device("cpu"):
        model = model_mod.Transformer(args, tok)
    model.eval()
    return model_mod, model, args, tok


def load_weights(model, shard_dir: str, log_every: int = 2000) -> dict:
    params = dict(model.named_parameters())
    loaded, skipped = set(), []
    t0 = time.time()
    files = sorted(p for p in os.listdir(shard_dir) if p.endswith(".safetensors"))
    count = 0
    pending_wo_a = {}
    for fname in files:
        path = os.path.join(shard_dir, fname)
        header, data_start = read_header(path)
        with open(path, "rb", buffering=0) as f:
            for src_name, info in header.items():
                name = map_name(src_name)
                if name is None:
                    skipped.append(src_name)
                    continue
                if name.endswith("attn.wo_a.weight") or name.endswith("attn.wo_a.scale"):
                    pending_wo_a[name] = read_tensor(f, data_start, info)
                    w, s = name.replace(".scale", ".weight"), name.replace(".weight", ".scale")
                    if w in pending_wo_a and s in pending_wo_a:
                        weight, scale = pending_wo_a.pop(w), pending_wo_a.pop(s)
                        ob, ib = weight.size(0) // scale.size(0), weight.size(1) // scale.size(1)
                        deq = (weight.float().unflatten(0, (-1, ob)).unflatten(-1, (-1, ib))
                               * scale.float()[:, None, :, None]).flatten(2, 3).flatten(0, 1)
                        p = params[w]
                        p.data = deq.to(torch.float32) if p.dtype == torch.bfloat16 else deq.to(p.dtype)
                        loaded.add(w)
                    continue
                if name not in params:
                    raise KeyError(f"unexpected checkpoint tensor {src_name} -> {name}")
                p = params[name]
                st_dtype = ST_DTYPES[info["dtype"]]
                if list(p.shape) != list(info["shape"]):
                    raise ValueError(f"shape mismatch {name}: model {tuple(p.shape)} vs ckpt {info['shape']}")
                same_bytes = (p.dtype == st_dtype) or (
                    p.dtype == torch.float4_e2m1fn_x2 and st_dtype in (torch.int8, torch.uint8))
                if same_bytes:
                    if not p.data.is_contiguous():
                        p.data = p.data.contiguous()
                    read_into(f, data_start + info["data_offsets"][0], p.data)
                else:
                    tmp = read_tensor(f, data_start, info)
                    p.data = tmp.to(torch.float32) if p.dtype == torch.bfloat16 else tmp.to(p.dtype)
                loaded.add(name)
                count += 1
                if count % log_every == 0:
                    print(f"  loaded {count} tensors, {time.time() - t0:.0f}s ({fname})", flush=True)
    # every bf16 parameter becomes fp32 so activations can stay fp32 end to end
    for name, p in params.items():
        if p.dtype == torch.bfloat16:
            p.data = p.data.float()
    missing = sorted(set(params) - loaded)
    print(f"loaded {len(loaded)} tensors in {time.time() - t0:.0f}s; skipped {len(skipped)}; missing {len(missing)}",
          flush=True)
    return {"loaded": len(loaded), "skipped": len(skipped), "missing": missing}


def _vnorm(t: torch.Tensor) -> float:
    return float(t.float().norm())


def block_decomp(layer, x: torch.Tensor, pre_mix: torch.Tensor, positions: list[int]) -> tuple:
    """Block.forward with per-sublayer records at `positions` (same math, same order)."""
    recs = {p: {"layer": layer.layer_id, "pos": p} for p in positions}
    residual = x
    attn_pre, attn_post, attn_comb = layer.hc_mixes(x, layer.hc_attn_fn, layer.hc_attn_scale, layer.hc_attn_base)
    a_in = layer.attn_norm(layer.hc_pre(x, pre_mix))
    a_out = layer.attn(a_in, 0)
    x = layer.hc_post(a_out, residual, attn_post, attn_comb)
    for p, r in recs.items():
        r.update(in_norm=_vnorm(residual[0, p]), attn_out=_vnorm(a_out[0, p]),
                 attn_post=[round(float(v), 4) for v in attn_post[0, p]],
                 attn_comb_max=float(attn_comb[0, p].abs().max()), mid_norm=_vnorm(x[0, p]))

    residual = x
    ffn_pre, ffn_post, ffn_comb = layer.hc_mixes(x, layer.hc_ffn_fn, layer.hc_ffn_scale, layer.hc_ffn_base)
    f_in = layer.ffn_norm(layer.hc_pre(x, attn_pre))
    f_out = layer.ffn(f_in)
    x = layer.hc_post(f_out, residual, ffn_post, ffn_comb)
    moe = layer.ffn
    for p, r in recs.items():
        row = f_in[0, p:p + 1].reshape(1, -1)
        weights, indices = moe.gate(row)
        experts = []
        for k in range(indices.size(1)):
            e = int(indices[0, k])
            ex = moe.experts[e]
            g, u = ex.w1(row).float(), ex.w3(row).float()
            act = F.silu(torch.clamp(g, max=ex.swiglu_limit) if ex.swiglu_limit > 0 else g) * \
                (torch.clamp(u, -ex.swiglu_limit, ex.swiglu_limit) if ex.swiglu_limit > 0 else u)
            y = ex(row, weights[0, k].view(1, 1))
            experts.append({"id": e, "w": round(float(weights[0, k]), 4), "out": _vnorm(y),
                            "act_absmax": float(act.abs().max()), "g_absmax": float(g.abs().max()),
                            "u_absmax": float(u.abs().max())})
        r.update(ffn_in=_vnorm(f_in[0, p]), experts=experts, shared_out=_vnorm(moe.shared_experts(row)),
                 ffn_out=_vnorm(f_out[0, p]), ffn_post=[round(float(v), 4) for v in ffn_post[0, p]],
                 ffn_comb_max=float(ffn_comb[0, p].abs().max()), out_norm=_vnorm(x[0, p]))
    return x, ffn_pre, list(recs.values())


def gate_scores(gate, x: torch.Tensor) -> torch.Tensor:
    """Gate.forward's selection scores (raw score + bias) for x: [n, dim] -> [n, n_experts]."""
    scores = F.linear(x.float(), gate.weight.float()) / gate.gate_temp
    if gate.score_func == "softmax":
        scores = scores.softmax(dim=-1)
    elif gate.score_func == "sigmoid":
        scores = scores.sigmoid()
    else:
        scores = F.softplus(scores).sqrt()
    return scores + gate.bias.float()


@contextlib.contextmanager
def bias_patch(model, deltas: dict):
    """Temporarily add deltas to router biases in memory: {layer: {expert: delta}}. Always restored."""
    saved = []
    try:
        for layer, per_expert in deltas.items():
            bias = model.layers[layer].ffn.gate.bias
            for e, d in per_expert.items():
                saved.append((bias, e, bias.data[e].clone()))
                bias.data[e] += d
        yield
    finally:
        for bias, e, v in reversed(saved):
            bias.data[e] = v


@torch.inference_mode()
def forward_probe(model, model_mod, input_ids: list[int], gate_off: dict | None = None,
                  lens_positions: list[int] | None = None, lens_topk: int = 5,
                  decomp_layers: set | None = None, decomp_positions: list[int] | None = None,
                  keep_layers: set | None = None, keep_positions: list[int] | None = None,
                  route_layers: set | None = None, edits: dict | None = None) -> dict:
    """Replica of Transformer.forward (text only) with probes.

    gate_off: {engram_layer_id: positions (list) or "all"} -> engram gate forced to 0 there.
              Hashes are always computed unmasked, so neighbouring n-grams are unaffected.
    lens_positions: positions to record per-layer residual norms and logit-lens top-k for.
    route_layers: layers whose router selection scores (score + bias, [seq, n_experts]) are returned.
    edits: {layer: fn(h) -> h} applied to the residual ([1, seq, hc, dim]) right after that layer.
    Returns logits for every position plus probe records.
    """
    x = torch.tensor([input_ids], dtype=torch.long)
    seqlen = x.size(1)
    hashes = model.engram_hash(x, 0, None)
    lens_positions = lens_positions or []
    decomp = []
    kept = {}
    routes = {}
    hooks = []
    for li in route_layers or ():
        def hook(mod, inp, out, li=li):
            # block_decomp re-calls the gate on single rows after the full-sequence call; keep the latter
            routes.setdefault(li, gate_scores(mod, inp[0]))
        hooks.append(model.layers[li].ffn.gate.register_forward_hook(hook))
    try:
        res = _forward_body(model, model_mod, x, seqlen, hashes, gate_off, lens_positions, lens_topk,
                            decomp_layers, decomp_positions, keep_layers, keep_positions, decomp, kept, edits)
    finally:
        for h_ in hooks:
            h_.remove()
    res["routes"] = routes
    return res


def _forward_body(model, model_mod, x, seqlen, hashes, gate_off, lens_positions, lens_topk,
                  decomp_layers, decomp_positions, keep_layers, keep_positions, decomp, kept, edits=None) -> dict:
    h = model.embed(x)
    h = h.unsqueeze(2).repeat(1, 1, model.hc_mult, 1)
    pre_mix = model_mod.make_identity_pre_mix(h, model.hc_mult)
    lens = []

    def record(tag, h_, pre_):
        if not lens_positions:
            return
        collapsed = model.layers[0].hc_pre(h_, pre_)
        logits = model.head(model.norm(collapsed), full_logits=True)[0]
        for pos in lens_positions:
            probs = torch.softmax(logits[pos].float(), -1)
            top = torch.topk(probs, lens_topk)
            lens.append({"tag": tag, "pos": pos, "norm": float(h_[0, pos].float().norm()),
                         "top": [(int(i), float(p)) for p, i in zip(top.values, top.indices)]})

    for i, layer in enumerate(model.layers):
        if layer.engram is not None:
            mask = None
            if gate_off and layer.layer_id in gate_off:
                sel = gate_off[layer.layer_id]
                mask = torch.ones(1, seqlen, dtype=torch.bool)
                if sel == "all":
                    mask[:] = False
                else:
                    mask[0, list(sel)] = False
            h = layer.engram(h, hashes[:, :, layer.engram.layer_hash_index, :], mask)
            record(f"after_engram_{i}", h, pre_mix)
        if decomp_layers and i in decomp_layers:
            h, pre_mix, recs = block_decomp(layer, h, pre_mix, decomp_positions)
            decomp.extend(recs)
        else:
            h, pre_mix = layer(h, 0, pre_mix, None)
        if edits and i in edits:
            h = edits[i](h)
        record(f"after_layer_{i}", h, pre_mix)
        if keep_layers and i in keep_layers:
            kept[i] = h[0, keep_positions].flatten(1).float().clone()
    h = model.layers[-1].hc_pre(h, pre_mix)
    if keep_positions:
        kept["final"] = model.norm(h)[0, keep_positions].float().clone()
    logits = model.head(model.norm(h), full_logits=True)[0]
    return {"logits": logits, "lens": lens, "hashes": hashes[0], "decomp": decomp, "kept": kept}
