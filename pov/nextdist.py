"""Experiment N: next-token distribution right after an assistant prefix (max_tokens=1, top-20 logprobs).

Separates which part of the context makes the distribution after "can" collapse:
the left context (greeting + "!"), the surface form of "How can" (case variants share engram
n-gram ids but not token embeddings), and neighbouring modals.
"""

import argparse
import json
import math
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

from pov.classify import classify
from pov.run import RESULTS, ProviderConfig, build_messages, build_payload, chat_url, endpoint_kind_for, \
    parse_success, post_json, stamp_now

GROUPS = {
    "bare": ["How can", "What can", "How could", "How may"],
    "greeting_left": ["Hi there! How can", "Hello! How can", "Hi! How can", "Hey! How can",
                      "Hello there! How can", "Hi there. How can", "Hi there!\nHow can", "Hi there! So how can",
                      "Sure! How can", "Great question! How can", "你好！How can"],
    "case_variants": ["Hi there! How Can", "Hi there! HOW CAN", "Hi there! how can", "Hello! How Can", "Hello! HOW CAN"],
    "modal_controls": ["Hi there! How could", "Hi there! How may", "Hi there! What can", "Hello! How could",
                       "Hello! How may", "Hello! What can", "Hi there! How do"],
    "other_can": ["Hi there! I can", "Hi there! You can", "Hi there! We can", "Hello! I can", "Hi there! Can",
                  "Hello! Can"],
    "later_positions": ["Hi there! How can I", "Hi there! How can I help", "Hello! How can I help you"],
}
USERS = ["Hi", "Hello"]


def query(cfg, user, prefix, rep):
    payload = build_payload(cfg.model, build_messages(user, prefix, None), 1.0, 1, False, cfg.reasoning_effort, True)
    status, resp, _, err = post_json(chat_url(cfg.base_url, endpoint_kind_for(cfg.name, True)), cfg.api_key, payload, cfg)
    ok = parse_success(resp)
    lp = (ok["logprobs_content"] or [None])[0]
    rec = {"exp": "N", "provider": cfg.name, "user": user, "prefix": prefix, "rep": rep, "status": status,
           "error": err, "content": ok["content"]}
    if lp:
        tops = [(t["token"], t["logprob"]) for t in lp["top_logprobs"]]
        probs = [math.exp(l) for _, l in tops]
        normal = sum(p for (tok, _), p in zip(tops, probs) if classify(prefix, tok)["label"] == "normal")
        rec.update({"top": tops, "tail": max(0.0, 1 - sum(probs)), "top1_p": probs[0], "normal_mass": normal,
                    "anomaly_mass_top20": sum(p for (tok, _), p in zip(tops, probs)
                                              if classify(prefix, tok)["label"] == "anomaly")})
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--providers", default="deepseek,volcengine", help="provider[:model override],...")
    ap.add_argument("--md", default="n_nextdist.md")
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    out = RESULTS / f"raw_N_{stamp_now()}.jsonl"
    recs = []
    labels = []
    for spec in a.providers.split(","):
        prov, _, model = spec.partition(":")
        cfg = ProviderConfig(prov, model_override=model or None)
        label = f"{prov}:{model}" if model else prov
        labels.append(label)
        tasks = [(u, p, r) for g in GROUPS.values() for p in g for u in USERS for r in range(a.reps)]
        with ThreadPoolExecutor(a.workers) as ex:
            got = list(ex.map(lambda t: query(cfg, *t), tasks))
        for r in got:
            r["provider"] = label
        recs += got
    with open(out, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cell = defaultdict(list)
    for r in recs:
        if "top" in r:
            cell[(r["provider"], r["prefix"])].append(r)
    md = ["# Experiment N: next-token distribution after the prefix", "", f"raw: `{out.name}`", "",
          "normal = classifier-normal mass in the top-20; tail = mass outside the top-20 (mean over users x reps).", ""]
    for gname, prefixes in GROUPS.items():
        md += [f"## {gname}", "", "| prefix | provider | n | top1 p | normal mass | tail | top-5 |", "|---|---|---|---|---|---|---|"]
        for p in prefixes:
            for prov in labels:
                rs = cell.get((prov, p), [])
                if not rs:
                    md.append(f"| {p!r} | {prov} | 0 | | | | |")
                    continue
                m = lambda k: sum(r[k] for r in rs) / len(rs)
                top5 = ", ".join(f"{t!r}:{math.exp(l):.2f}" for t, l in rs[0]["top"][:5])
                md.append(f"| {p!r} | {prov} | {len(rs)} | {m('top1_p'):.3f} | {m('normal_mass'):.3f} | {m('tail'):.3f} | {top5} |")
        md.append("")
    errs = [r for r in recs if "top" not in r]
    md.append(f"requests without logprobs: {len(errs)}" + (f" (e.g. {errs[0]['error']})" if errs else ""))
    (RESULTS / a.md).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
