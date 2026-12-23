"""What gets written right after a collapse point (1214 vs 1017 on volcengine)."""

import json
from concurrent.futures import ThreadPoolExecutor

from pov.run import RESULTS, ProviderConfig, build_messages, build_payload, chat_url, parse_success, post_json

M1017 = "deepseek-v4-1-flash-261017"
CASES = [
    (None, "Hi", "Hi there! How can"),
    (None, "Thanks!", "You're welcome! If you"),
    (None, "Hi", "Hi there! How do"),
    (M1017, "Hello", "Hello! How can I assist you today? Feel free"),
    (M1017, "Hey", "Hey! What can I do for you today? Let me know what you"),
]


def go(case):
    model, user, prefix = case
    cfg = ProviderConfig("volcengine", model_override=model)
    payload = build_payload(cfg.model, build_messages(user, prefix, None), 1.0, 32, False, "", False)
    _, resp, _, err = post_json(chat_url(cfg.base_url, "chat"), cfg.api_key, payload, cfg)
    return parse_success(resp)["content"] or f"<error {err}>"


def main(n: int = 10):
    md = ["# Continuations sampled at collapse points (T=1, volcengine)", ""]
    raw = []
    for case in CASES:
        with ThreadPoolExecutor(8) as ex:
            outs = list(ex.map(go, [case] * n))
        raw.append({"model": case[0] or "1214", "user": case[1], "prefix": case[2], "outputs": outs})
        md += [f"## {case[0] or '1214'} | user={case[1]!r} | prefix=...{case[2][-40:]!r}", ""]
        md += [f"- {o[:90]!r}" for o in outs] + [""]
    (RESULTS / "collapse_samples.md").write_text("\n".join(md), encoding="utf-8")
    (RESULTS / "raw_collapse_samples.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
