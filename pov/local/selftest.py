"""R0 self-test: a small randomly initialised model (with engram) through the CPU kernels.

Checks shapes and plumbing of kernel_cpu + forward_probe, like the official `python model.py`
self-test. Also checks the CPU kernels against direct fp32 references.
"""

import pathlib
import sys
from types import SimpleNamespace

import torch

from pov.local import kernel_cpu as K
from pov.local.cpu_model import bias_patch, forward_probe, import_official


def check_kernels():
    torch.manual_seed(0)
    a = torch.randn(7, 256)
    q, s = K.act_quant(a, 32, "ue8m0", torch.float8_e8m0fnu)
    deq = (q.float().unflatten(-1, (-1, 32)) * s.float().unsqueeze(-1)).flatten(-2)
    assert (deq - a).abs().max() / a.abs().max() < 0.07, "act_quant roundtrip"
    w = torch.randn(64, 256)
    wq = (w / 0.01).clamp(-448, 448).to(torch.float8_e4m3fn)
    ws = torch.full((2, 8), 0.01).to(torch.float8_e8m0fnu)
    ref = deq @ (wq.float() * ws.float().repeat_interleave(32, 0).repeat_interleave(32, 1)).t()
    out = K.fp8_gemm(q, s, wq, ws, torch.float8_e8m0fnu, 32)
    assert torch.allclose(out, ref, rtol=1e-4, atol=1e-3), "fp8_gemm"
    vals = torch.tensor([0.25, 0.75, 1.25, 1.75, 2.5, 3.5, 5.0, 7.0, -0.74, -0.76, 0.1])
    assert K._round_fp4(vals).tolist() == [0.0, 1.0, 1.0, 2.0, 2.0, 4.0, 4.0, 6.0, -0.5, -1.0, 0.0], K._round_fp4(vals)
    raw = torch.zeros(1, 16, dtype=torch.uint8)
    raw[0, 0], raw[0, 1] = 0x21, 0xF7
    packed = raw.view(torch.float4_e2m1fn_x2)
    scale = torch.full((1, 1), 2.0).to(torch.float8_e8m0fnu)
    assert K.dequant_fp4(packed, scale)[0, :4].tolist() == [1.0, 2.0, 12.0, -12.0]
    # sparse attention vs dense softmax with sink
    b, m, h, d, n = 1, 3, 4, 8, 5
    qq, kv, sink = torch.randn(b, m, h, d), torch.randn(b, n, d), torch.randn(h)
    idx = torch.tensor([[[0, 1, -1], [2, 3, 4], [-1, -1, -1]]], dtype=torch.int32)
    o = K.sparse_attn(qq, kv, sink, idx, 0.5)
    for mi in range(m):
        sel = [i for i in idx[0, mi].tolist() if i >= 0]
        for hi in range(h):
            if not sel:
                assert o[0, mi, hi].abs().max() == 0
                continue
            sc = (kv[0, sel] @ qq[0, mi, hi]) * 0.5
            p = torch.exp(torch.cat([sc, sink[hi:hi + 1]]) - torch.cat([sc, sink[hi:hi + 1]]).max())
            p = p / p.sum()
            assert torch.allclose(o[0, mi, hi], (p[:-1, None] * kv[0, sel]).sum(0), atol=1e-5)
    print("kernel checks ok")


def random_init(model):
    g = torch.Generator().manual_seed(0)
    for name, p in model.named_parameters():
        if p.dtype == torch.float8_e4m3fn:
            p.data = (torch.randn(p.shape, generator=g) * 2).to(torch.float8_e4m3fn)
        elif p.dtype == torch.float8_e8m0fnu:
            p.data = torch.full(p.shape, 2.0 ** -5).to(torch.float8_e8m0fnu)
        elif p.dtype == torch.float4_e2m1fn_x2:
            p.data = torch.randint(0, 256, p.shape, dtype=torch.uint8, generator=g).view(torch.float4_e2m1fn_x2)
        elif "norm" in name or name.endswith("q_weight") or name.endswith("k_weight"):
            p.data = torch.ones(p.shape, dtype=p.dtype)
        elif "attn_sink" in name or name.endswith(".bias"):
            p.data = torch.zeros(p.shape, dtype=p.dtype)
        else:
            p.data = (torch.randn(p.shape, generator=g) * 0.02).to(p.dtype if p.dtype != torch.bfloat16 else torch.float32)


def main(official="weights/official/1214"):
    check_kernels()
    from pov.weights.s2_hash import TokenizerShim
    off = pathlib.Path(official)
    model_mod = import_official(str(off / "inference"))
    import engram as engram_mod  # the release's engram.py, now on sys.path
    tok = TokenizerShim(off / "tokenizer.json")
    ev = 1000
    probe = SimpleNamespace(engram_layer_ids=(1,), engram_max_ngram_size=4, engram_vocab_size=ev,
                            engram_n_heads=2, engram_head_dim=64, engram_num_embeddings=(0,))
    layout = engram_mod.EngramLayout.from_args(probe)
    rows = sum(p for per in layout.primes[0] for p in per)
    args = model_mod.ModelArgs(max_batch_size=1, max_seq_len=256, dspark_block_size=0, vision_n_layers=0,
                               engram_layer_ids=(1,), engram_max_ngram_size=4, engram_vocab_size=ev,
                               engram_n_heads=2, engram_head_dim=64, engram_num_embeddings=(rows,),
                               engram_compressed_vocab_size=99092, candidate_source_layer=-1)
    torch.set_default_dtype(torch.float32)
    model = model_mod.Transformer(args, tok)
    random_init(model)
    ids = torch.randint(0, 120000, (150,)).tolist()
    out = forward_probe(model, model_mod, ids, lens_positions=[149])
    assert out["logits"].shape == (150, args.vocab_size) and torch.isfinite(out["logits"]).all()
    out2 = forward_probe(model, model_mod, ids, gate_off={1: [149]}, lens_positions=[149])
    d_last = (out2["logits"][149] - out["logits"][149]).abs().max().item()
    d_prev = (out2["logits"][148] - out["logits"][148]).abs().max().item()
    print(f"forward ok; gate_off at last pos changes last logits by {d_last:.4g}, previous pos by {d_prev:.4g}")
    assert d_last > 0 and d_prev == 0
    K.FAST = False
    ref = forward_probe(model, model_mod, ids)["logits"]
    K.FAST = True
    K.FP8_CACHE.clear()
    fast = forward_probe(model, model_mod, ids)["logits"]
    fast2 = forward_probe(model, model_mod, ids)["logits"]  # served from the fp8 cache
    rel = ((fast - ref).abs().max() / ref.abs().max()).item()
    print(f"fast vs reference kernels: max rel logit diff {rel:.2e}; cached rerun identical: {torch.equal(fast, fast2)}")
    assert rel < 1e-3 and torch.equal(fast, fast2)
    K.ATTN_LOG = []
    forward_probe(model, model_mod, ids)
    log, K.ATTN_LOG = K.ATTN_LOG, None
    assert len(log) == args.n_layers and log[0]["sink"].shape == (150, args.n_heads)
    print(f"attn log ok: {len(log)} layers, sink(last) layer0 mean {float(log[0]['sink'][-1].mean()):.3f}")
    dec = forward_probe(model, model_mod, ids, decomp_layers=set(range(args.n_layers)), decomp_positions=[149])
    assert torch.equal(dec["logits"], fast) and len(dec["decomp"]) == args.n_layers
    d0 = dec["decomp"][0]
    assert len(d0["experts"]) == args.n_activated_experts and d0["out_norm"] > 0
    print(f"decomp ok: identical logits, L0 in={d0['in_norm']:.2f} ffn={d0['ffn_out']:.2f} out={d0['out_norm']:.2f}")
    kept = forward_probe(model, model_mod, ids, keep_layers={0, 2}, keep_positions=[0, 149])["kept"]
    assert set(kept) == {0, 2, "final"} and kept[0].shape == (2, args.hc_mult * args.dim)
    print("keep ok")
    gate = model.layers[2].ffn.gate
    seen = {}
    hk = gate.register_forward_hook(lambda m, i, o: seen.update(idx=o[1]))
    r = forward_probe(model, model_mod, ids, route_layers={2})
    hk.remove()
    mine = r["routes"][2].topk(gate.topk, dim=-1)[1].sort(-1)[0]
    assert torch.equal(mine, seen["idx"].sort(-1)[0]), "gate_scores disagrees with Gate.forward"
    before = gate.bias.detach().clone()
    with bias_patch(model, {2: {5: -100.0}}):
        patched = forward_probe(model, model_mod, ids, route_layers={2})
        assert not (patched["routes"][2].topk(gate.topk, dim=-1)[1] == 5).any()
    assert torch.equal(gate.bias.detach(), before)
    assert torch.equal(forward_probe(model, model_mod, ids)["logits"], fast)
    print("routes + bias_patch ok (patched expert never selected, bias and logits restored)")
    print("selftest ok")


if __name__ == "__main__":
    main(*sys.argv[1:])
