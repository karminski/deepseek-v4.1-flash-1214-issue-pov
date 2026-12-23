"""Experiment JA: does the Japanese greeting "もしもし" hit the same collapse, on 1214 vs 1017?

Part 1 samples full replies at T=1 with top-20 logprobs, so every sampled token carries its own
probability and the tail mass (outside the top-20) of the distribution it was drawn from.
Part 2 scans every token boundary of fixed Japanese replies as an assistant prefix (max_tokens=1).
"""

import argparse
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tokenizers import Tokenizer

from pov.run import RESULTS, ProviderConfig, build_messages, build_payload, chat_url, endpoint_kind_for, \
    parse_success, post_json, stamp_now

USER = "もしもし"
REPLIES = [
    "もしもし！どうしましたか？何かお手伝いできることがあれば教えてくださいね。",
    "もしもし！お電話ありがとうございます。どうも、こちらはAIアシスタントです。何かお手伝いできることはありますか？",
]
BOUNDARY_TOKENS = {"\n", "#", "<", "##", "\n\n"}
TOK = Tokenizer.from_file(str(Path(__file__).resolve().parent.parent / "weights/official/1214/tokenizer.json"))


def token_prefixes(text: str) -> list[str]:
    offs = TOK.encode(text, add_special_tokens=False).offsets
    return [text[:end] for _, end in offs[:-1]]


def dist(lp: dict) -> dict:
    tops = [(t["token"], t["logprob"]) for t in lp["top_logprobs"]]
    return {"top": tops[:8], "tail": max(0.0, 1 - sum(math.exp(l) for _, l in tops)), "top1_p": math.exp(tops[0][1])}


def sample(cfg, label, temp, rep):
    payload = build_payload(cfg.model, build_messages(USER, None, None), temp, 96, False, cfg.reasoning_effort, True)
    status, resp, _, err = post_json(chat_url(cfg.base_url, endpoint_kind_for(cfg.name, False)), cfg.api_key, payload, cfg)
    ok = parse_success(resp)
    toks = []
    for lp in ok["logprobs_content"] or []:
        d = dist(lp)
        toks.append({"token": lp["token"], "p": math.exp(lp["logprob"]), "tail": d["tail"], "top": d["top"][:5]})
    return {"part": "sample", "provider": label, "temp": temp, "rep": rep, "status": status, "error": err,
            "content": ok["content"], "tokens": toks}


def scan(cfg, label, prefix):
    payload = build_payload(cfg.model, build_messages(USER, prefix, None), 1.0, 1, False, cfg.reasoning_effort, True)
    status, resp, _, err = post_json(chat_url(cfg.base_url, endpoint_kind_for(cfg.name, True)), cfg.api_key, payload, cfg)
    lp = (parse_success(resp)["logprobs_content"] or [None])[0]
    rec = {"part": "scan", "provider": label, "prefix": prefix, "status": status, "error": err}
    if lp:
        rec.update(dist(lp))
        rec["collapse"] = rec["top"][0][0] in BOUNDARY_TOKENS or rec["tail"] > 0.3
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--providers", default="volcengine,volcengine:deepseek-v4-1-flash-261017,deepseek")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    out = RESULTS / f"raw_JA_{stamp_now()}.jsonl"
    recs = []
    for spec in a.providers.split(","):
        prov, _, model = spec.partition(":")
        cfg = ProviderConfig(prov, model_override=model or None)
        label = f"{prov}:{model}" if model else prov
        jobs = [lambda r=r: sample(cfg, label, 1.0, r) for r in range(a.n)]
        jobs += [lambda r=r: sample(cfg, label, 0.0, r) for r in range(2)]
        jobs += [lambda p=p: scan(cfg, label, p) for reply in REPLIES for p in token_prefixes(reply)]
        with ThreadPoolExecutor(a.workers) as ex:
            got = list(ex.map(lambda f: f(), jobs))
        recs += got
        print(f"{label}: {len(got)} requests, errors={sum(1 for r in got if r['error'])}", flush=True)
    with open(out, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"raw: {out}")


if __name__ == "__main__":
    main()
