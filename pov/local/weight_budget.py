"""Byte budget per weight class from the shard headers (no tensor data read)."""

import collections
import glob
import os
import sys

from pov.local.cpu_model import map_name, read_header

SIZE = {"F8_E4M3": 1, "F8_E8M0": 1, "BF16": 2, "F32": 4, "I8": 1, "U8": 1}


def classify(name: str, dtype: str) -> str:
    if ".engram.embed." in name:
        return "engram_table"
    if ".ffn.experts." in name:
        return "routed_experts"
    if dtype == "F8_E4M3":
        return "dense_fp8"
    return f"other_{dtype}"


def main(shard_dir: str):
    total = collections.Counter()
    elems = collections.Counter()
    for path in sorted(glob.glob(os.path.join(shard_dir, "model-*.safetensors"))):
        header, _ = read_header(path)
        for src, info in header.items():
            name = map_name(src)
            if name is None:
                continue
            n = 1
            for d in info["shape"]:
                n *= d
            c = classify(name, info["dtype"])
            total[c] += n * SIZE[info["dtype"]]
            elems[c] += n * (2 if info["dtype"] in ("I8", "U8") else 1)
    for c in sorted(total):
        print(f"{c:<16} stored {total[c] / 1e9:8.1f} GB   as fp32 {elems[c] * 4 / 1e9:8.1f} GB")


if __name__ == "__main__":
    main(sys.argv[1])
