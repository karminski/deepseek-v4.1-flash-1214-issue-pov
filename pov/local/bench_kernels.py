"""Reference vs fast CPU kernels at the released expert / dense shapes: agreement and timing."""

import sys
import time

import torch

from pov.local import kernel_cpu as K


def rand_fp4(n, k, g):
    b = torch.randint(0, 256, (n, k // 2), dtype=torch.uint8, generator=g).view(torch.float4_e2m1fn_x2)
    s = (2.0 ** torch.randint(-8, -4, (n, k // 32), generator=g).float()).to(torch.float8_e8m0fnu)
    return b, s


def rand_fp8(n, k, g):
    b = (torch.randn(n, k, generator=g) * 50).clamp(-448, 448).to(torch.float8_e4m3fn)
    s = (2.0 ** torch.randint(-10, -6, (n // 32, k // 32), generator=g).float()).to(torch.float8_e8m0fnu)
    return b, s


def timeit(fn, reps=3):
    fn()
    t0 = time.perf_counter()
    for _ in range(reps):
        fn()
    return (time.perf_counter() - t0) / reps


def run(fn_name, fn, reps):
    K.FAST = False
    ref = fn()
    t_ref = timeit(fn, reps)
    K.FAST = True
    K.FP8_CACHE.clear()
    out = fn()
    t_fast = timeit(fn, reps)
    err = ((out - ref).abs().max() / ref.abs().max().clamp_min(1e-12)).item()
    print(f"{fn_name:<34} ref {t_ref * 1e3:9.1f} ms   fast {t_fast * 1e3:9.1f} ms   x{t_ref / t_fast:6.1f}   rel err {err:.2e}")
    assert err < 1e-4, fn_name


def main(threads=None):
    if threads:
        torch.set_num_threads(int(threads))
    print("threads", torch.get_num_threads())
    g = torch.Generator().manual_seed(0)
    for m in (1, 2, 4, 16):
        for (n, k) in ((2304, 5120), (5120, 2304)):
            b, s = rand_fp4(n, k, g)
            x = torch.randn(m, k, generator=g)
            q, qs = K.act_quant(x, 32, "ue8m0", torch.float8_e8m0fnu)
            run(f"fp4_gemm m={m} [{n},{k}]", lambda: K.fp4_gemm(q, qs, b, s, torch.float8_e8m0fnu, 32), 3)
    for m in (1, 16):
        b, s = rand_fp8(4096, 5120, g)
        x = torch.randn(m, 5120, generator=g)
        q, qs = K.act_quant(x, 32, "ue8m0", torch.float8_e8m0fnu)
        run(f"fp8_gemm m={m} [4096,5120] (cached)", lambda: K.fp8_gemm(q, qs, b, s, torch.float8_e8m0fnu, 32), 3)
    b, s = rand_fp4(2304, 5120, g)
    K.FAST = True
    t = timeit(lambda: K.dequant_fp4(b, s), 3)
    K.FAST = False
    t_ref = timeit(lambda: K.dequant_fp4(b, s), 3)
    print(f"{'dequant_fp4 [2304,5120]':<34} ref {t_ref * 1e3:9.1f} ms   fast {t * 1e3:9.1f} ms   x{t_ref / t:6.1f}")
    K.FAST = True


if __name__ == "__main__":
    main(*sys.argv[1:])
