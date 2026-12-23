"""Experiment S: sampling fidelity.

Does the served token stream follow the distribution the same response reports in its logprobs?
For each generated token we know the reported top-20 and the chosen token's logprob, so:
  - expected number of picks outside the top-20 = sum of tail mass (1 - sum top-20 probs)
  - with top_p < 1 any pick outside the nucleus (computed from the reported top-20) is a violation
A model-weight problem puts mass on bad tokens (picks look likely under the reported distribution);
a sampler / speculative-decoding acceptance problem produces picks the reported distribution
calls nearly impossible.
"""

import argparse
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from pov.classify import classify
from pov.run import (RESULTS, ProviderConfig, build_messages, build_payload, chat_url, endpoint_kind_for,
                     now_iso, parse_success, post_json, stamp_now)

PROMPTS = [
    ("Hi", None),
    ("Hello", None),
    ("你好", None),
    ("Explain what a hash table is in two sentences.", None),
    ("Hi", "How can"),
]
SETTINGS = [
    {"name": "T1", "temperature": 1.0, "top_p": 1.0},
    {"name": "T1_p0.5", "temperature": 1.0, "top_p": 0.5},
    {"name": "T0.3", "temperature": 0.3, "top_p": 1.0},
]
LOW_LP = -9.0


def token_stats(item: dict, top_p: float) -> dict:
    tops = [(t["token"], t["logprob"]) for t in item["top_logprobs"] if t.get("logprob") is not None]
    probs = [math.exp(lp) for _, lp in tops if lp > -1000]
    tail = max(0.0, 1.0 - sum(probs))
    rank = next((i for i, (tok, _) in enumerate(tops) if tok == item["token"]), None)
    nucleus, acc = set(), 0.0
    for tok, lp in sorted(tops, key=lambda x: -x[1]):
        nucleus.add(tok)
        acc += math.exp(lp)
        if acc >= top_p:
            break
    low_mass = sum(p for p in probs if math.log(p) < LOW_LP) + tail
    return {"lp": item["logprob"], "rank": rank, "tail": tail, "low_mass": low_mass,
            "outside_nucleus": top_p < 1.0 and acc >= top_p and item["token"] not in nucleus,
            "top1": tops[0][0] if tops else None, "top1_lp": tops[0][1] if tops else None}


def one(cfg: ProviderConfig, user: str, prefix, setting: dict, idx: int, max_tokens: int) -> dict:
    kind = endpoint_kind_for(cfg.name, prefix is not None)
    payload = build_payload(cfg.model, build_messages(user, prefix, None), setting["temperature"], max_tokens,
                            False, cfg.reasoning_effort, True)
    if setting["top_p"] < 1.0:
        payload["top_p"] = setting["top_p"]
    status, resp, latency, err = post_json(chat_url(cfg.base_url, kind), cfg.api_key, payload, cfg)
    ok = parse_success(resp)
    rec = {"exp": "S", "provider": cfg.name, "model_returned": ok["model_returned"],
           "system_fingerprint": ok["system_fingerprint"], "user": user, "prefix": prefix,
           "setting": setting["name"], "temperature": setting["temperature"], "top_p": setting["top_p"],
           "sample_idx": idx, "ts": now_iso(), "status": status, "error": err, "latency_s": round(latency, 3),
           "content": ok["content"], "finish_reason": ok["finish_reason"], "tokens": []}
    for i, item in enumerate(ok["logprobs_content"] or []):
        st = token_stats(item, setting["top_p"])
        rec["tokens"].append({"i": i, "token": item["token"], **st})
    if prefix is not None and ok["content"] is not None:
        rec["label"] = classify(prefix, ok["content"])["label"]
    return rec


def summarize(recs: list[dict]) -> list[str]:
    from collections import defaultdict
    cells = defaultdict(list)
    for r in recs:
        cells[(r["provider"], r["setting"])].append(r)
    lines = ["| provider | setting | responses | tokens | picks outside top-20 (obs / expected) | "
             f"picks with logprob < {LOW_LP} (obs / expected upper bound) | outside nucleus | non-top1 picks |",
             "|---|---|---|---|---|---|---|---|"]
    for (prov, setting), rs in sorted(cells.items()):
        toks = [t for r in rs for t in r["tokens"]]
        out20 = sum(t["rank"] is None for t in toks)
        exp20 = sum(t["tail"] for t in toks)
        low = sum(t["lp"] is not None and t["lp"] < LOW_LP for t in toks)
        exp_low = sum(t["low_mass"] for t in toks)
        nuc = sum(t["outside_nucleus"] for t in toks)
        non1 = sum(t["rank"] not in (0,) for t in toks)
        lines.append(f"| {prov} | {setting} | {len(rs)} | {len(toks)} | {out20} / {exp20:.2f} | {low} / {exp_low:.2f} | "
                     f"{nuc} | {non1} |")
    return lines


def examples(recs: list[dict], k: int = 25) -> list[str]:
    ev = []
    for r in recs:
        for t in r["tokens"]:
            if (t["lp"] is not None and t["lp"] < LOW_LP) or t["outside_nucleus"]:
                ctx = "".join(x["token"] for x in r["tokens"][max(0, t["i"] - 6):t["i"]])
                ev.append(f"- {r['provider']} {r['setting']} user={r['user']!r} prefix={r['prefix']!r} pos={t['i']}: "
                          f"...{ctx!r} + **{t['token']!r}** (lp={t['lp']:.2f}, top1={t['top1']!r} {t['top1_lp']:.2f}, "
                          f"tail={t['tail']:.1e})")
    return ev[:k] + ([f"- ... {len(ev) - k} more"] if len(ev) > k else [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--providers", default="deepseek,volcengine")
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--max-tokens", type=int, default=48)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    stamp = stamp_now()
    out = RESULTS / f"raw_S_{stamp}.jsonl"
    recs = []
    for prov in a.providers.split(","):
        cfg = ProviderConfig(prov)
        tasks = [(u, p, s, i) for (u, p) in PROMPTS for s in SETTINGS for i in range(a.n)]
        t0 = time.time()
        with ThreadPoolExecutor(a.workers) as ex, open(out, "a", encoding="utf-8") as f:
            futs = [ex.submit(one, cfg, u, p, s, i, a.max_tokens) for (u, p, s, i) in tasks]
            for n, fut in enumerate(as_completed(futs), 1):
                r = fut.result()
                recs.append(r)
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                if n % 100 == 0:
                    print(f"{prov}: {n}/{len(tasks)} ({time.time() - t0:.0f}s)", flush=True)
    md = ["# Experiment S: sampling fidelity", "", f"raw: `{out.name}`", ""] + summarize(recs) + \
         ["", "## Low-probability / out-of-nucleus picks", ""] + examples(recs, 60)
    (RESULTS / "s_fidelity.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:12 + len(SETTINGS) * 2]))


if __name__ == "__main__":
    main()
