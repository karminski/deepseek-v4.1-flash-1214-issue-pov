"""Experiment V: does padding the system prompt with repeated "very" suppress the opening collapse?

Arms:
  E_short     "You are a helpful assistant."
  V6          "You are a very very very very very very helpful assistant."
  V270        "You are a " + "very " * N + "helpful assistant." with N chosen so the system prompt adds ~270 tokens
  D_neutral   ~270 tokens of ordinary assistant instructions (the arm that worked in L2)

Opening derail: within the first 80 characters, a word is glued to markup/CJK/newline junk, or a "can"
continuation is classified as an anomaly with its real left context.
"""

import argparse
import json
import math
import re
from concurrent.futures import ThreadPoolExecutor

from pov.classify import CJK_RE, classify
from pov.run import RESULTS, ProviderConfig, build_messages, build_payload, chat_url, endpoint_kind_for, \
    parse_success, post_json, stamp_now

USERS = ["Hi", "Hello", "Hey", "hi there", "Good morning", "Thanks!", "Can you help me?", "What can you do?"]
D_NEUTRAL = (
    "You are a helpful assistant. Answer the user's questions clearly and accurately. "
    "When the user greets you, greet them back briefly and ask how you can help. "
    "Keep answers concise unless the user asks for more detail. Use plain language and avoid jargon "
    "when it is not needed. If a question is ambiguous, ask a short clarifying question before answering. "
    "When you give instructions, use numbered steps. When you show code, use fenced code blocks and name "
    "the language. If you are not sure about a fact, say so instead of guessing. Do not invent sources, "
    "links, or quotations. Be polite and patient, and match the user's language: reply in Chinese when the "
    "user writes in Chinese and in English when the user writes in English. Respect the user's privacy and "
    "do not ask for personal information that is not needed for the task. If a request is unsafe or illegal, "
    "decline briefly and suggest a safer alternative. For math, show the key steps of the calculation. "
    "For writing tasks, follow the requested tone, length, and format. For comparisons, list the main "
    "differences first and then give a short recommendation. Summaries should keep the original meaning "
    "and leave out minor details. When the user thanks you, reply briefly and offer further help."
)
# the reply talks about the odd prompt itself instead of just answering
META_RE = re.compile(r"(?i)very very|[“\"']very[”\"']s?|string of|cut off|didn'?t come through|system prompt|"
                     r"repeated|repetition")
JUNK_AFTER_WORD = re.compile(r"[A-Za-z](?=[#<$`|\\{}\[\]~^]|\n(?![\n\-*\d]))")


def opening_derail(text: str) -> str | None:
    head = text[:80]
    m = JUNK_AFTER_WORD.search(head)
    if m:
        return f"junk@{m.end()}"
    if CJK_RE.search(head):
        return "cjk"
    for m in re.finditer(r"\bcan\b", head):
        if classify(text[:m.end()], text[m.end():m.end() + 12])["label"] == "anomaly":
            return f"can@{m.end()}"
    return None


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def call(cfg, system, user, max_tokens):
    payload = build_payload(cfg.model, build_messages(user, None, system), 1.0, max_tokens, False,
                            cfg.reasoning_effort, False)
    status, resp, _, err = post_json(chat_url(cfg.base_url, endpoint_kind_for(cfg.name, False)), cfg.api_key,
                                     payload, cfg)
    ps = parse_success(resp)
    return {"status": status, "error": err, "content": ps["content"] or "", "usage": ps["usage"]}


def prompt_tokens(cfg, system) -> int:
    r = call(cfg, system, "Hi", 1)
    return (r["usage"] or {}).get("prompt_tokens", 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--providers", default="deepseek,volcengine")
    ap.add_argument("--n", type=int, default=12, help="samples per user prompt per arm")
    ap.add_argument("--max-tokens", type=int, default=200)
    ap.add_argument("--target-delta", type=int, default=270)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    stamp = stamp_now()
    md = ["# Experiment V: repeated 'very' padding in the system prompt", ""]
    for prov in a.providers.split(","):
        cfg = ProviderConfig(prov)
        base = prompt_tokens(cfg, "You are a helpful assistant.")
        per_very = (prompt_tokens(cfg, "You are a " + "very " * 50 + "helpful assistant.") - base) / 50
        n_very = round(a.target_delta / per_very)
        arms = {
            "E_short": "You are a helpful assistant.",
            "V6": "You are a " + "very " * 6 + "helpful assistant.",
            "V270": "You are a " + "very " * n_very + "helpful assistant.",
            "D_neutral": D_NEUTRAL,
        }
        ptok = {k: prompt_tokens(cfg, s) for k, s in arms.items()}
        print(f"{prov}: {per_very:.2f} tokens per 'very', N={n_very}; prompt tokens {ptok}", flush=True)
        jobs = [(arm, u, i) for arm in arms for u in USERS for i in range(a.n)]
        with ThreadPoolExecutor(a.workers) as ex:
            recs = list(ex.map(lambda j: {"provider": prov, "arm": j[0], "user": j[1], "i": j[2],
                                          **call(cfg, arms[j[0]], j[1], a.max_tokens)}, jobs))
        for r in recs:
            r["derail"] = opening_derail(r["content"]) if not r["error"] else None
        with open(RESULTS / f"raw_V_{prov}_{stamp}.jsonl", "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        md += [f"## {prov}", "", f"{per_very:.2f} tokens per `very`; V270 uses N={n_very}. Prompt tokens: {ptok}", "",
               "| arm | n | opening derail | 95% CI | 'Hi'/'Hello'/'Hey' derail | mean completion tok | talks about the prompt |",
               "|---|---|---|---|---|---|---|"]
        for arm in arms:
            ok = [r for r in recs if r["arm"] == arm and not r["error"]]
            k = sum(bool(r["derail"]) for r in ok)
            g = [r for r in ok if r["user"] in ("Hi", "Hello", "Hey")]
            kg = sum(bool(r["derail"]) for r in g)
            lo, hi = wilson(k, len(ok))
            ct = [(r["usage"] or {}).get("completion_tokens", 0) for r in ok]
            echo = sum(bool(META_RE.search(r["content"])) for r in ok)
            md.append(f"| {arm} | {len(ok)} | {k}/{len(ok)} ({k / max(len(ok), 1):.3f}) | [{lo:.3f}, {hi:.3f}] | "
                      f"{kg}/{len(g)} | {sum(ct) / max(len(ct), 1):.1f} | {echo} |")
        md += ["", "Derailed examples:", ""]
        for arm in arms:
            ex_ = [r for r in recs if r["arm"] == arm and r["derail"]][:4]
            md += [f"- {arm} ({r['user']!r}, {r['derail']}): {r['content'][:100]!r}" for r in ex_]
        md += ["", "V270 sample replies:", ""]
        md += [f"- ({r['user']!r}) {r['content'][:120]!r}" for r in recs if r["arm"] == "V270"][:8]
        md.append("")
    out = RESULTS / "v_very_padding.md"
    out.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
