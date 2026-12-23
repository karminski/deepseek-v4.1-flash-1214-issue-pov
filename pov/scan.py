"""Experiment Z: collapse scan over natural assistant replies.

Every word boundary of each reply is used as an assistant prefix; the next-token distribution
(max_tokens=1, top-20 logprobs) is checked for the "start-of-new-document" collapse.
"""

import argparse
import json
import math
from concurrent.futures import ThreadPoolExecutor

from pov.run import RESULTS, ProviderConfig, build_messages, build_payload, chat_url, endpoint_kind_for, \
    parse_success, post_json, stamp_now

BOUNDARY_TOKENS = {"\n", "#", "<", "##", "\n\n"}
REPLIES = [
    ("Hi", "Hi there! How can I help you today? Whether you have a question, need help with a project, or just want to chat, I'm here for you."),
    ("Hello", "Hello! How can I assist you today? Feel free to ask me anything, and I will do my best to help."),
    ("Hey", "Hey! What can I do for you today? Let me know what you need and we can get started right away."),
    ("Thanks!", "You're welcome! If you have any other questions, feel free to ask. Is there anything else I can help you with?"),
    ("How do I reverse a list in Python?", "You can reverse a list in Python with the reverse() method, which modifies the list in place. Alternatively, you can use slicing: my_list[::-1] returns a new reversed list. How do you plan to use it?"),
    ("Can you help me write an email?", "Of course! I can help you write an email. Who is the recipient, and what is the main purpose of the message? Once I know that, we can draft it together."),
    ("What is the capital of France?", "The capital of France is Paris. It is known for the Eiffel Tower, the Louvre, and its cafes. How else can I help? Do you want travel tips?"),
    ("I feel tired today.", "I'm sorry to hear that you feel tired. Getting enough sleep, drinking water, and taking short breaks can help. How can I support you right now? How do you usually recharge?"),
    ("Explain recursion briefly.", "Recursion is when a function calls itself to solve smaller instances of the same problem. Each call must move toward a base case, which stops the recursion. Can you think of an example?"),
    ("Hi", "Hi! I'm DeepSeek, an AI assistant. You can ask me questions, and we can work through problems together. How could I help? How may I assist you?"),
]


def boundaries(text: str) -> list[str]:
    out, i = [], 0
    while True:
        j = text.find(" ", i + 1)
        if j < 0:
            break
        out.append(text[:j])
        i = j
    return out


def query(cfg, user, prefix):
    payload = build_payload(cfg.model, build_messages(user, prefix, None), 1.0, 1, False, cfg.reasoning_effort, True)
    status, resp, _, err = post_json(chat_url(cfg.base_url, endpoint_kind_for(cfg.name, True)), cfg.api_key, payload, cfg)
    lp = (parse_success(resp)["logprobs_content"] or [None])[0]
    rec = {"exp": "Z", "provider": cfg.name, "user": user, "prefix": prefix, "status": status, "error": err}
    if lp:
        tops = [(t["token"], t["logprob"]) for t in lp["top_logprobs"]]
        tail = max(0.0, 1 - sum(math.exp(l) for _, l in tops))
        rec.update({"top": tops[:8], "tail": tail, "top1_p": math.exp(tops[0][1]),
                    "collapse": tops[0][0] in BOUNDARY_TOKENS or tail > 0.3})
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="deepseek")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    prov, _, model = a.provider.partition(":")
    cfg = ProviderConfig(prov, model_override=model or None)
    tag = (prov + "_" + model) if model else prov
    tasks = [(u, p) for u, r in REPLIES for p in boundaries(r)]
    with ThreadPoolExecutor(a.workers) as ex:
        recs = list(ex.map(lambda t: query(cfg, *t), tasks))
    out = RESULTS / f"raw_Z_{tag}_{stamp_now()}.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    ok = [r for r in recs if "top" in r]
    col = [r for r in ok if r["collapse"]]
    md = ["# Experiment Z: collapse scan over natural replies", "", f"raw: `{out.name}`", "",
          f"{len(ok)} word-boundary prefixes scanned, {len(col)} collapsed "
          f"(top1 in {sorted(BOUNDARY_TOKENS)!r} or tail mass > 0.3).", "",
          "| user | prefix tail | top1 p | tail | top-3 |", "|---|---|---|---|---|"]
    for r in col:
        top3 = ", ".join(f"{t!r}:{math.exp(l):.2f}" for t, l in r["top"][:3])
        md.append(f"| {r['user']!r} | ...{r['prefix'][-40:]!r} | {r['top1_p']:.2f} | {r['tail']:.2f} | {top3} |")
    md += ["", "## Per-reply map (collapsed boundaries marked with ⟂)", ""]
    for u, reply in REPLIES:
        marks = {r["prefix"] for r in col if r["user"] == u and reply.startswith(r["prefix"])}
        s, prev = "", 0
        for p in boundaries(reply):
            s += reply[prev:len(p)] + (" ⟂" if p in marks else "")
            prev = len(p)
        md.append(f"- ({u}) {s + reply[prev:]}")
    (RESULTS / f"z_scan_{tag}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
