"""Experiment B0: is the collapsed distribution the model's "start of document" distribution?

Compares the next-token distribution at a collapsed chat position with the raw-completion
(/beta/completions, no chat template) distribution for near-empty prompts.
"""

import json
import math

from pov.run import RESULTS, ProviderConfig, build_messages, build_payload, chat_url, parse_success, post_json


def raw_completion(cfg, prompt: str) -> dict:
    payload = {"model": cfg.model, "prompt": prompt, "max_tokens": 1, "temperature": 1.0, "logprobs": 20}
    status, resp, _, err = post_json(cfg.base_url.rstrip("/") + "/beta/completions", cfg.api_key, payload, cfg)
    if err or not resp:
        return {"error": err, "status": status}
    lp = resp["choices"][0].get("logprobs") or {}
    tops = (lp.get("top_logprobs") or [{}])[0]
    return {"top": sorted(tops.items(), key=lambda kv: -kv[1])}


def chat_next(cfg, user: str, prefix: str) -> dict:
    payload = build_payload(cfg.model, build_messages(user, prefix, None), 1.0, 1, False, cfg.reasoning_effort, True)
    status, resp, _, err = post_json(chat_url(cfg.base_url, "beta_prefix"), cfg.api_key, payload, cfg)
    lp = (parse_success(resp)["logprobs_content"] or [None])[0]
    return {"top": [(t["token"], t["logprob"]) for t in lp["top_logprobs"]]} if lp else {"error": err}


def tv_distance(a: list, b: list) -> float:
    pa, pb = {t: math.exp(l) for t, l in a}, {t: math.exp(l) for t, l in b}
    keys = set(pa) | set(pb)
    return 0.5 * sum(abs(pa.get(k, 0) - pb.get(k, 0)) for k in keys)


def main():
    cfg = ProviderConfig("deepseek")
    dists = {
        "chat collapsed: Hi / 'Hi there! How can'": chat_next(cfg, "Hi", "Hi there! How can"),
        "chat collapsed: Thanks! / \"You're welcome! If you\"": chat_next(cfg, "Thanks!", "You're welcome! If you"),
        "chat healthy: Hi / 'How can'": chat_next(cfg, "Hi", "How can"),
        "raw prompt ''": raw_completion(cfg, ""),
        "raw prompt '\\n'": raw_completion(cfg, "\n"),
        "raw prompt ' '": raw_completion(cfg, " "),
        "raw prompt 'Hi there! How can'": raw_completion(cfg, "Hi there! How can"),
    }
    ref = dists["chat collapsed: Hi / 'Hi there! How can'"].get("top")
    md = ["# Experiment B0: collapsed distribution vs start-of-document distribution", "",
          "TV = total variation distance over the union of the two top-20 lists, against the first row.", "",
          "| distribution | TV vs collapsed | top-8 |", "|---|---|---|"]
    for name, d in dists.items():
        if "top" not in d:
            md.append(f"| {name} | | error: {d.get('error')} |")
            continue
        top8 = ", ".join(f"{t!r}:{math.exp(l):.3f}" for t, l in d["top"][:8])
        md.append(f"| {name} | {tv_distance(ref, d['top']):.3f} | {top8} |")
    (RESULTS / "b0_docstart.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (RESULTS / "raw_B0.json").write_text(json.dumps(dists, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
