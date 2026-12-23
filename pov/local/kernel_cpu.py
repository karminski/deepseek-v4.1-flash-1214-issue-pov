"""Pure-torch CPU drop-in for the official inference/kernel.py (tilelang, CUDA-only).

Same function names and signatures. Quantization is emulated exactly as the kernels do it
(block amax, power-of-two or linear scales, saturating casts, round-to-nearest-even), and every
GEMM dequantizes to fp32 and runs in fp32.
"""

from typing import Optional

import torch

FP8_MAX = 448.0
FP4_MAX = 6.0
_FP4_VALUES = torch.tensor([0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0])
_FP4_BOUNDS = torch.tensor([0.25, 0.75, 1.25, 1.75, 2.5, 3.5, 5.0])
# a value exactly on a boundary rounds to the even code; these boundaries round up
_FP4_TIES_UP = torch.tensor([0.75, 1.75, 3.5])
_FP4_TABLE = torch.tensor([0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 0.0, -0.5, -1.0, -1.5, -2.0, -3.0, -4.0, -6.0])


def _pow2_ceil(x: torch.Tensor) -> torch.Tensor:
    """2 ** ceil(log2(x)) computed from the float32 bits, like fast_round_scale."""
    bits = x.float().contiguous().view(torch.int32)
    exp = ((bits >> 23) & 0xFF) - 127 + ((bits & 0x7FFFFF) != 0).int()
    return torch.exp2(exp.float())


def _round_fp4(x: torch.Tensor) -> torch.Tensor:
    """Round to the nearest e2m1 value (ties to even), saturating at +-6."""
    a = x.abs().clamp(max=FP4_MAX)
    idx = torch.bucketize(a, _FP4_BOUNDS.to(a.device), right=False)
    ties = torch.isin(a, _FP4_TIES_UP.to(a.device))
    idx = idx + ties.long()
    return torch.copysign(_FP4_VALUES.to(a.device)[idx], x)


def _to_scale_dtype(s: torch.Tensor, scale_dtype: torch.dtype) -> torch.Tensor:
    return s if scale_dtype == torch.float32 else s.to(scale_dtype)


def act_quant(
    x: torch.Tensor,
    block_size: int = 128,
    scale_fmt: Optional[str] = None,
    scale_dtype: torch.dtype = torch.float32,
    inplace: bool = False,
):
    n = x.size(-1)
    assert n % block_size == 0
    xf = x.float().unflatten(-1, (n // block_size, block_size))
    amax = xf.abs().amax(-1, keepdim=True).clamp_min(1e-4)
    s = _pow2_ceil(amax / FP8_MAX) if scale_fmt is not None else amax / FP8_MAX
    q = (xf / s).clamp(-FP8_MAX, FP8_MAX).to(torch.float8_e4m3fn)
    if inplace:
        x.copy_((q.float() * s).flatten(-2).to(x.dtype))
        return x
    return q.flatten(-2), _to_scale_dtype(s.squeeze(-1), scale_dtype)


def fp4_act_quant(
    x: torch.Tensor,
    block_size: int = 32,
    inplace: bool = False,
    scale_dtype: torch.dtype = torch.float8_e8m0fnu,
):
    assert scale_dtype in (torch.float8_e8m0fnu, torch.float8_e4m3fn)
    n = x.size(-1)
    assert n % block_size == 0
    xf = x.float().unflatten(-1, (n // block_size, block_size))
    amax = xf.abs().amax(-1, keepdim=True)
    if scale_dtype == torch.float8_e4m3fn:
        amax = amax.clamp_min(6 * 2 ** -9)
        s = (amax / FP4_MAX).to(torch.float8_e4m3fn).float()
    else:
        amax = amax.clamp_min(6 * 2 ** -126)
        s = _pow2_ceil(amax / FP4_MAX)
    q = _round_fp4((xf / s).clamp(-FP4_MAX, FP4_MAX))
    if inplace:
        x.copy_((q * s).flatten(-2).to(x.dtype))
        return x
    raise NotImplementedError("packed fp4 output is not used by the model on CPU")


def _expand_act_scale(a_s: torch.Tensor, k: int) -> torch.Tensor:
    m = a_s.numel() // a_s.size(-1)
    s = a_s.float().reshape(m, -1)
    return s.repeat_interleave(k // s.size(1), dim=1)


def _dequant_act(a: torch.Tensor, a_s: torch.Tensor, k: int) -> torch.Tensor:
    m = a.numel() // k
    s = a_s.float().reshape(m, -1)
    return (a.reshape(m, s.size(1), k // s.size(1)).float() * s.unsqueeze(-1)).reshape(m, k)


def dequant_fp8_ref(b: torch.Tensor, b_s: torch.Tensor, block_size: int) -> torch.Tensor:
    n, k = b.shape
    bs = b_s.float()
    return b.float() * bs.repeat_interleave(block_size, 0)[:n].repeat_interleave(block_size, 1)[:, :k]


def dequant_fp8(b: torch.Tensor, b_s: torch.Tensor, block_size: int) -> torch.Tensor:
    n, k = b.shape
    if n % block_size or k % block_size:
        return dequant_fp8_ref(b, b_s, block_size)
    w = b.float().view(n // block_size, block_size, k // block_size, block_size)
    return w.mul_(b_s.float()[:, None, :, None]).view(n, k)


def _fp8_weight(b: torch.Tensor, b_s: torch.Tensor, block_size: int) -> torch.Tensor:
    if not FAST:
        return dequant_fp8_ref(b, b_s, block_size)
    key = (b.data_ptr(), b_s.data_ptr(), tuple(b.shape))
    w = FP8_CACHE.get(key)
    if w is None:
        w = dequant_fp8(b, b_s, block_size)
        if CACHE_FP8:
            FP8_CACHE[key] = w
    return w


def fp8_gemm(
    a: torch.Tensor,
    a_s: torch.Tensor,
    b: torch.Tensor,
    b_s: torch.Tensor,
    scale_dtype: torch.dtype = torch.float32,
    block_size: int = 128,
) -> torch.Tensor:
    k = a.size(-1)
    m = a.numel() // k
    n = b.size(0)
    af = _dequant_act(a, a_s, k) if FAST else a.reshape(m, k).float() * _expand_act_scale(a_s, k)
    c = af @ _fp8_weight(b, b_s, block_size).t()
    return c.reshape(*a.shape[:-1], n).to(torch.get_default_dtype())


def dequant_fp4_ref(b: torch.Tensor, b_s: torch.Tensor) -> torch.Tensor:
    """[N, K//2] float4_e2m1fn_x2 + [N, K//32] e8m0 -> [N, K] fp32. Low nibble is the even element."""
    u = b.view(torch.uint8)
    table = _FP4_TABLE.to(u.device)
    vals = torch.stack([table[(u & 0x0F).long()], table[(u >> 4).long()]], dim=-1).flatten(-2)
    return vals * b_s.float().repeat_interleave(32, dim=1)


# byte -> (low nibble value, high nibble value)
_FP4_PAIR_LUT = torch.stack([_FP4_TABLE[torch.arange(256) & 0x0F], _FP4_TABLE[torch.arange(256) >> 4]], dim=-1)


def dequant_fp4(b: torch.Tensor, b_s: torch.Tensor) -> torch.Tensor:
    if not FAST:
        return dequant_fp4_ref(b, b_s)
    u = b.view(torch.uint8)
    n, kh = u.shape
    vals = torch.index_select(_FP4_PAIR_LUT, 0, u.reshape(-1).to(torch.int32))  # [n*kh, 2]
    vals = vals.view(n, -1, 32).mul_(b_s.float().unsqueeze(-1))
    return vals.view(n, kh * 2)


def fp4_gemm(
    a: torch.Tensor,
    a_s: torch.Tensor,
    b: torch.Tensor,
    b_s: torch.Tensor,
    scale_dtype: torch.dtype = torch.float32,
    act_block_size: int = 128,
) -> torch.Tensor:
    k = a.size(-1)
    m = a.numel() // k
    n = b.size(0)
    if not FAST:
        af = a.reshape(m, k).float() * _expand_act_scale(a_s, k)
        c = af @ dequant_fp4_ref(b, b_s).t()
    else:
        c = _dequant_act(a, a_s, k) @ dequant_fp4(b, b_s).t()
    return c.reshape(*a.shape[:-1], n).to(torch.get_default_dtype())


def sparse_attn(q: torch.Tensor, kv: torch.Tensor, attn_sink: torch.Tensor, topk_idxs: torch.Tensor,
                softmax_scale: float) -> torch.Tensor:
    """q [b,m,h,d], kv [b,n,d], attn_sink [h], topk_idxs [b,m,k] (-1 = empty) -> [b,m,h,d]."""
    b, m, h, d = q.shape
    idx = topk_idxs.long()
    valid = idx >= 0
    gathered = torch.gather(
        kv.float().unsqueeze(1).expand(b, m, -1, d), 2, idx.clamp_min(0).unsqueeze(-1).expand(-1, -1, -1, d)
    )  # [b,m,k,d]
    gathered = gathered * valid.unsqueeze(-1)
    scores = torch.einsum("bmhd,bmkd->bmhk", q.float(), gathered) * softmax_scale
    scores = scores.masked_fill(~valid.unsqueeze(2), float("-inf"))
    sink = attn_sink.float().view(1, 1, h, 1)
    mx = torch.maximum(scores.amax(-1, keepdim=True), torch.full_like(sink.expand(b, m, h, 1), -1e30))
    p = torch.exp(scores - mx)
    denom = p.sum(-1, keepdim=True) + torch.exp(sink - mx)
    o = torch.einsum("bmhk,bmkd->bmhd", p, gathered) / denom
    if ATTN_LOG is not None:
        w = p / denom
        ATTN_LOG.append({
            "sink": (torch.exp(sink - mx) / denom)[0, :, :, 0].clone(),  # [m, h]
            "entropy": -(w * torch.log(w.clamp_min(1e-30))).sum(-1)[0].clone(),  # [m, h]
            "n_valid": valid[0].sum(-1).clone(),  # [m]
        })
    return o.to(q.dtype)


# When set to a list, sparse_attn appends one record per call (one call per layer, in layer order).
ATTN_LOG: list | None = None

# FAST=False restores the plain reference kernels. Dense fp8 weights are dequantized once and
# cached (~27 GB fp32 for the released model); call FP8_CACHE.clear() after editing such weights.
FAST = True
CACHE_FP8 = True
FP8_CACHE: dict = {}


def hc_split_sinkhorn(mixes: torch.Tensor, hc_scale: torch.Tensor, hc_base: torch.Tensor, hc_mult: int = 4,
                      sinkhorn_iters: int = 20, eps: float = 1e-6):
    hc = hc_mult
    m = mixes.float()
    sc, base = hc_scale.float(), hc_base.float()
    pre = torch.sigmoid(m[..., :hc] * sc[0] + base[:hc]) + eps
    post = 2 * torch.sigmoid(m[..., hc:2 * hc] * sc[1] + base[hc:2 * hc])
    comb = (m[..., 2 * hc:] * sc[2] + base[2 * hc:]).unflatten(-1, (hc, hc))
    comb = torch.softmax(comb, dim=-1) + eps
    comb = comb / (comb.sum(-2, keepdim=True) + eps)
    for _ in range(sinkhorn_iters - 1):
        comb = comb / (comb.sum(-1, keepdim=True) + eps)
        comb = comb / (comb.sum(-2, keepdim=True) + eps)
    return pre, post, comb
