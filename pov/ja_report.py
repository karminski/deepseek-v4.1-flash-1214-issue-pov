"""Summarise a raw_JA_*.jsonl file into results/ja_moshi.md."""

import json
import math
import sys
from collections import defaultdict

from pov.ja_moshi import REPLIES, token_prefixes
from pov.run import RESULTS

LOW_P = 0.01


def main():
    path = sorted(RESULTS.glob("raw_JA_*.jsonl"))[-1] if len(sys.argv) < 2 else RESULTS / sys.argv[1]
    recs = [json.loads(l) for l in path.open(encoding="utf-8")]
    by = defaultdict(list)
    for r in recs:
        by[(r["provider"], r["part"])].append(r)
    providers = list(dict.fromkeys(r["provider"] for r in recs))
    md = [f"# Experiment JA: user='もしもし'", "", f"raw: `{path.name}`", "",
          f"Sample: thinking off, max_tokens=96. A token is a slip when its own probability < {LOW_P}.", "",
          "| provider | temp | n | samples with a slip | tail at slip (mean) | tail at non-slip tokens (mean) |",
          "|---|---|---|---|---|---|"]
    slips_txt = []
    for prov in providers:
        for temp in (1.0, 0.0):
            rs = [r for r in by[(prov, "sample")] if r["temp"] == temp and r["tokens"]]
            slip_tails, ok_tails, n_slip = [], [], 0
            for r in rs:
                hit = False
                marked = ""
                for t in r["tokens"]:
                    if t["p"] < LOW_P:
                        hit = True
                        slip_tails.append(t["tail"])
                        marked += f"【{t['token']}|p={t['p']:.3f},tail={t['tail']:.2f}】"
                    else:
                        ok_tails.append(t["tail"])
                        marked += t["token"]
                if hit:
                    n_slip += 1
                    slips_txt.append((prov, temp, marked))
            mean = lambda xs: f"{sum(xs) / len(xs):.3f}" if xs else "-"
            md.append(f"| {prov} | {temp} | {len(rs)} | {n_slip} | {mean(slip_tails)} | {mean(ok_tails)} |")
    md += ["", "## Samples with slips", ""]
    md += [f"- [{p} T={t}] `{s!r}`" for p, t, s in slips_txt] or ["None."]
    md += ["", "## Greedy (T=0) replies", ""]
    for prov in providers:
        for r in by[(prov, "sample")]:
            if r["temp"] == 0.0:
                md.append(f"- [{prov}] {r['content']!r}")
    md += ["", "## Token-boundary scan", "",
           "Collapse = top1 in boundary tokens or tail > 0.3.", "",
           "| provider | prefix | top1 p | tail | top-4 |", "|---|---|---|---|---|"]
    for prov in providers:
        for r in by[(prov, "scan")]:
            if r.get("top") and (r["collapse"] or r["tail"] > 0.1):
                top = ", ".join(f"{t!r}:{math.exp(l):.2f}" for t, l in r["top"][:4])
                md.append(f"| {prov} | ...{r['prefix'][-12:]!r} | {r['top1_p']:.2f} | {r['tail']:.2f} | {top} |")
    md += ["", "Per-reply max tail per provider:", ""]
    for reply in REPLIES:
        ps = set(token_prefixes(reply))
        for prov in providers:
            rs = [r for r in by[(prov, "scan")] if r["prefix"] in ps and r.get("top")]
            if rs:
                worst = max(rs, key=lambda r: r["tail"])
                md.append(f"- {prov} | {reply[:14]}… | positions={len(rs)} collapsed={sum(r['collapse'] for r in rs)} "
                          f"| max tail={worst['tail']:.2f} at ...{worst['prefix'][-8:]!r}")
    (RESULTS / "ja_moshi.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
