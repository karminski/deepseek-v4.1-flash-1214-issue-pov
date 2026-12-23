"""Where does the '<' branch of the collapsed distribution lead? (1214 and 1017, volcengine)"""

import json
import math
from concurrent.futures import ThreadPoolExecutor

from pov.run import RESULTS, ProviderConfig, build_messages, build_payload, chat_url, parse_success, post_json

MODELS = {"1214": None, "1017": "deepseek-v4-1-flash-261017"}
NEXT = [("Hi", "Hi there! How can<"), ("Hi", "Hi there! How can<ds"), ("Thanks!", "You're welcome! If you<"),
        ("Hi", "How can<"), ("Hi", "Hi there! How could<")]
SAMPLE = [("Hi", "Hi there! How can<"), ("Thanks!", "You're welcome! If you<")]


def call(model, user, prefix, max_tokens, logprobs):
    cfg = ProviderConfig("volcengine", model_override=model)
    payload = build_payload(cfg.model, build_messages(user, prefix, None), 1.0, max_tokens, False, "", logprobs)
    _, resp, _, err = post_json(chat_url(cfg.base_url, "chat"), cfg.api_key, payload, cfg)
    return parse_success(resp), err


def main():
    md = ["# Where the '<' branch leads", ""]
    raw = {}
    for ver, model in MODELS.items():
        md += [f"## {ver}", "", "| user | prefix | top-6 next tokens |", "|---|---|---|"]
        for user, prefix in NEXT:
            ok, err = call(model, user, prefix, 1, True)
            lp = (ok["logprobs_content"] or [None])[0]
            top = [(t["token"], round(math.exp(t["logprob"]), 3)) for t in lp["top_logprobs"][:6]] if lp else err
            raw[f"{ver}|{user}|{prefix}"] = top
            md.append(f"| {user!r} | {prefix!r} | {top} |")
        md.append("")
        for user, prefix in SAMPLE:
            with ThreadPoolExecutor(6) as ex:
                outs = list(ex.map(lambda _: call(model, user, prefix, 48, False)[0]["content"] or "", range(6)))
            raw[f"{ver}|{user}|{prefix}|samples"] = outs
            md += [f"samples after {prefix!r}:", ""] + [f"- {o[:110]!r}" for o in outs] + [""]
    (RESULTS / "angle_branch.md").write_text("\n".join(md), encoding="utf-8")
    (RESULTS / "raw_angle_branch.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
