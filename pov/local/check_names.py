"""Dry run of load_weights' name mapping: checkpoint headers vs model parameters (no data read)."""

import collections
import glob
import os
import pathlib
import re
import sys

from pov.local.cpu_model import build_model, map_name, read_header


def main(official: str, shard_dir: str):
    _, model, _, _ = build_model(pathlib.Path(official), 64)
    params = dict(model.named_parameters())
    unknown, seen = collections.Counter(), set()
    for path in sorted(glob.glob(os.path.join(shard_dir, "model-*.safetensors"))):
        header, _ = read_header(path)
        for src in header:
            if src == "__metadata__":
                continue
            name = map_name(src)
            if name is None:
                continue
            if name.endswith(".scale") and name.replace(".scale", ".weight") in params and name not in params:
                seen.add(name)  # folded into its weight (wo_a)
                continue
            if name in params:
                seen.add(name)
            else:
                unknown[re.sub(r"\.\d+\.", ".N.", name)] += 1
    missing = collections.Counter(re.sub(r"\.\d+\.", ".N.", n) for n in params if n not in seen)
    print("unknown checkpoint names:", dict(unknown) or "none")
    print("model params without a source:", dict(missing) or "none")


if __name__ == "__main__":
    main(*sys.argv[1:])
