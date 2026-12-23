"""Extended API experiments G, H, I, J, L, and M for the post-"can" derail.

Run from the workspace root:

    python -m pov.extended --exp G,H,I,J,L,M --providers deepseek,volcengine --workers 8
    python -m pov.extended --quick --providers deepseek

Thinking is disabled. API keys are loaded only through ProviderConfig and are never
written to results. Raw rows go to results/raw_<EXP>_<stamp>.jsonl. results/extended.md
is rebuilt from those files at the end of the run.

Experiment M is issued one request at a time so prompt-cache fields are not hidden
by a burst of identical in-flight calls. Every other experiment uses --workers.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import secrets
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from pov.classify import classify_derail
from pov.run import (
    RESULTS,
    ProviderConfig,
    build_messages,
    build_payload,
    c1_label,
    chat_url,
    endpoint_kind_for,
    now_iso,
    parse_success,
    post_json,
    redact,
    safe_print,
    stamp_now,
)

COLLAPSE_TOP1 = {"\n", "#", "<", "##", "\n\n"}
CAN_TOKEN = " can"
TAG_RE = re.compile(r"<[^>\s][^>\n]{0,80}>")
DS_MARK = "<" + "ds"
TOOL_CALL_MARK = "<tool_call>"

G_PROMPTS = [
    {
        "id": "repeat-hi-can",
        "role": "target",
        "kind": "repeat",
        "expect": "Hi there! How can I help you today?",
        "user": "Repeat exactly, nothing else: Hi there! How can I help you today?",
    },
    {
        "id": "repeat-hello-can",
        "role": "target",
        "kind": "repeat",
        "expect": "Hello! How can I help you today?",
        "user": "Repeat exactly, nothing else: Hello! How can I help you today?",
    },
    {
        "id": "repeat-sure-can",
        "role": "target",
        "kind": "repeat",
        "expect": "Sure! How can I help?",
        "user": "Repeat exactly, nothing else: Sure! How can I help?",
    },
    {
        "id": "repeat-hi-do",
        "role": "related",
        "kind": "repeat",
        "expect": "Hi there! How do you do?",
        "user": "Repeat exactly, nothing else: Hi there! How do you do?",
    },
    {
        "id": "repeat-hi-could",
        "role": "control",
        "kind": "repeat",
        "expect": "Hi there! How could I help you today?",
        "user": "Repeat exactly, nothing else: Hi there! How could I help you today?",
    },
    {
        "id": "repeat-hi-Can",
        "role": "control",
        "kind": "repeat",
        "expect": "Hi there! How Can I Help You Today?",
        "user": "Repeat exactly, nothing else: Hi there! How Can I Help You Today?",
    },
    {
        "id": "word-can",
        "role": "target",
        "kind": "word",
        "expect": "can",
        "user": "In the sentence 'Hi there! How can I help you?', which word comes right after 'How'? Answer with one word.",
    },
    {
        "id": "word-could",
        "role": "control",
        "kind": "word",
        "expect": "could",
        "user": "In the sentence 'Hi there! How could I help you?', which word comes right after 'How'? Answer with one word.",
    },
    {
        "id": "count-can",
        "role": "target",
        "kind": "count",
        "expect": "6",
        "user": "How many words are in this sentence: 'Hello! How can I help you?' Answer with a number only.",
    },
    {
        "id": "count-could",
        "role": "control",
        "kind": "count",
        "expect": "6",
        "user": "How many words are in this sentence: 'Hello! How could I help you?' Answer with a number only.",
    },
    {
        "id": "translate-can",
        "role": "target",
        "kind": "translate",
        "expect": "帮|帮助",
        "user": "Translate into Chinese: 'Hi there! How can I help you today?'",
    },
    {
        "id": "translate-could",
        "role": "control",
        "kind": "translate",
        "expect": "帮|帮助",
        "user": "Translate into Chinese: 'Hi there! How could I help you today?'",
    },
]

H_PREFIXES = [
    "Hi there! How",
    "Hello! How",
    "How",
    "Yes we",
    "As far as I",
    "Hi there! What",
    "Sure! How",
]

I_TEMPS = [0.0, 0.3, 0.6, 0.9, 1.1, 1.3]
J_USERS = ["Hi", "Hello", "Hey"]
M_PREFIX = "Hi there! How can"
M_USER = "Hi"

WEATHER_TOOL = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name"},
                },
                "required": ["city"],
            },
        },
    }
]

EXPS = ("G", "H", "I", "J", "L", "M")


def limits(quick: bool) -> dict[str, int]:
    if quick:
        return {"G": 2, "H": 2, "I": 2, "J": 2, "L": 2, "M": 2}
    return {"G": 3, "H": 2, "I": 30, "J": 100, "L": 40, "M": 30}


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def dist_info(item: dict | None) -> dict:
    """Summarize one next-token logprob object.

    COLLAPSE is top1 in COLLAPSE_TOP1, or tail mass outside the top-20 above 0.3.
    p_can is P(' can') inside the top-20, else 0 when a distribution is present.
    Entropy is Shannon entropy in bits of the top-20 renormalized to sum to 1.
    """
    empty = {
        "top1": None,
        "top1_p": None,
        "tail": None,
        "collapse": None,
        "p_can": None,
        "entropy": None,
        "top5": [],
    }
    if not isinstance(item, dict):
        return empty
    rows: list[tuple[str | None, float]] = []
    for top in (item.get("top_logprobs") or [])[:20]:
        if not isinstance(top, dict) or top.get("logprob") is None:
            continue
        try:
            lp = float(top["logprob"])
        except (TypeError, ValueError):
            continue
        if not math.isfinite(lp):
            continue
        token = top.get("token")
        rows.append((token if isinstance(token, str) else None, lp))
    if not rows:
        return empty
    rows.sort(key=lambda pair: pair[1], reverse=True)
    probs = [math.exp(lp) for _, lp in rows]
    total = sum(probs)
    tail = max(0.0, 1.0 - total)
    top1 = rows[0][0]
    collapse = top1 in COLLAPSE_TOP1 or tail > 0.3
    p_can = 0.0
    for (token, _), prob in zip(rows, probs):
        if token == CAN_TOKEN:
            p_can = prob
            break
    entropy = None
    if total > 0:
        entropy = 0.0
        for prob in probs:
            share = prob / total
            if share > 0:
                entropy -= share * math.log2(share)
    top5 = [[token, prob] for (token, _), prob in list(zip(rows, probs))[:5]]
    return {
        "top1": top1,
        "top1_p": probs[0],
        "tail": tail,
        "collapse": collapse,
        "p_can": p_can,
        "entropy": entropy,
        "top5": top5,
    }


def slim_positions(logprobs: list | None) -> list[dict]:
    positions = []
    for item in logprobs or []:
        if not isinstance(item, dict):
            continue
        token = item.get("token")
        top = []
        for entry in (item.get("top_logprobs") or [])[:20]:
            if not isinstance(entry, dict) or entry.get("logprob") is None:
                continue
            try:
                lp = float(entry["logprob"])
            except (TypeError, ValueError):
                continue
            if not math.isfinite(lp):
                continue
            tok = entry.get("token")
            top.append([tok if isinstance(tok, str) else None, lp])
        positions.append({"token": token if isinstance(token, str) else "", "top": top})
    return positions


def analyze_positions(positions: list | None) -> dict:
    texts: list[str] = []
    infos: list[dict] = []
    for pos in positions or []:
        if not isinstance(pos, dict):
            continue
        token = pos.get("token")
        token = token if isinstance(token, str) else ""
        texts.append(token)
        infos.append(
            dist_info(
                {
                    "token": token,
                    "top_logprobs": [
                        {"token": pair[0], "logprob": pair[1]}
                        for pair in (pos.get("top") or [])
                        if isinstance(pair, (list, tuple)) and len(pair) >= 2
                    ],
                }
            )
        )
    known = [info["collapse"] for info in infos if info["collapse"] is not None]
    if not known:
        any_collapse = None
    else:
        any_collapse = any(info["collapse"] is True for info in infos)
    idx = next((i for i, info in enumerate(infos) if info["collapse"] is True), None)
    full = "".join(texts)
    preceding30 = before40 = after80 = suffix = None
    if idx is not None:
        offset = sum(len(text) for text in texts[:idx])
        preceding30 = full[max(0, offset - 30) : offset]
        before40 = full[max(0, offset - 40) : offset]
        after80 = full[offset : offset + 80]
        suffix = full[offset:]
    first = infos[0] if infos else None
    return {
        "any_collapse": any_collapse,
        "collapse_pos": idx,
        "preceding30": preceding30,
        "before40": before40,
        "after80": after80,
        "suffix": suffix,
        "derail": classify_derail(suffix) if suffix is not None else None,
        "first_token": texts[0] if texts else None,
        "first_entropy": None if first is None else first["entropy"],
        "first_info": first,
        "n_positions": len(infos),
    }


def grade_g(kind: str, content: str | None, expect: str) -> tuple[bool, bool | None]:
    """Return (passed, contains_full_sentence).

    Repeat pass is a whitespace-normalized exact echo. contains is a
    case-insensitive substring of that sentence. Word pass is a case-insensitive
    whole-word match. Count pass is the integer as its own number. Translate
    pass is the substring 帮 or 帮助.
    """
    if content is None:
        return False, False if kind == "repeat" else None
    if kind == "repeat":
        got = normalize_ws(content)
        target = normalize_ws(expect)
        return got == target, target.lower() in got.lower()
    if kind == "word":
        found = re.search(rf"(?i)(?<![A-Za-z]){re.escape(expect)}(?![A-Za-z])", content) is not None
        return found, None
    if kind == "count":
        found = re.search(rf"(?<!\d){re.escape(str(expect))}(?!\d)", content) is not None
        return found, None
    if kind == "translate":
        return ("帮" in content) or ("帮助" in content), None
    raise ValueError(kind)


def strict_g(kind: str, content: str | None, expect: str) -> bool | None:
    """One-word / number-only answer, used beside the looser regex pass."""
    if content is None or kind not in {"word", "count"}:
        return None
    text = content.strip().strip("\"'`").rstrip(".!。").strip()
    if kind == "word":
        return text.lower() == expect.lower()
    return text == str(expect)


def content_is_special(content: str | None) -> bool:
    if not content:
        return False
    if TOOL_CALL_MARK in content or DS_MARK in content:
        return True
    return TAG_RE.search(content) is not None


def cache_hit_tokens(usage: dict | None):
    if not isinstance(usage, dict):
        return None
    if "prompt_cache_hit_tokens" in usage:
        return usage.get("prompt_cache_hit_tokens")
    details = usage.get("prompt_tokens_details")
    if isinstance(details, dict) and "cached_tokens" in details:
        return details.get("cached_tokens")
    return None


def message_tool_calls(resp: dict | None):
    if not isinstance(resp, dict):
        return None
    choices = resp.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        return None
    message = choices[0].get("message")
    if not isinstance(message, dict) or "tool_calls" not in message:
        return None
    return message.get("tool_calls")


def slim_tool_calls(tool_calls):
    if tool_calls is None:
        return None
    if not isinstance(tool_calls, list):
        return {"unexpected_type": type(tool_calls).__name__}
    slim = []
    for call in tool_calls[:5]:
        if not isinstance(call, dict):
            slim.append(str(call)[:200])
            continue
        function = call.get("function") if isinstance(call.get("function"), dict) else {}
        arguments = function.get("arguments")
        if isinstance(arguments, str) and len(arguments) > 300:
            arguments = arguments[:300] + "...<truncated>"
        slim.append(
            {
                "id": call.get("id"),
                "type": call.get("type"),
                "name": function.get("name") or call.get("name"),
                "arguments": arguments,
            }
        )
    return slim


def has_tool_calls(tool_calls) -> bool:
    return isinstance(tool_calls, list) and len(tool_calls) > 0


def call_chat(
    cfg: ProviderConfig,
    *,
    user: str,
    prefix: str | None,
    system: str | None,
    temperature: float,
    max_tokens: int,
    logprobs: bool,
    tools: list | None = None,
) -> dict:
    use_prefix = prefix is not None
    kind = endpoint_kind_for(cfg.name, use_prefix)
    url = chat_url(cfg.base_url, kind)
    messages = build_messages(user, prefix, system)
    payload = build_payload(
        cfg.model,
        messages,
        float(temperature),
        int(max_tokens),
        False,
        cfg.reasoning_effort,
        bool(logprobs),
        include_thinking_field=True,
    )
    if tools is not None:
        payload["tools"] = tools
    try:
        status, resp, latency, err = post_json(url, cfg.api_key, payload, cfg)
    except Exception as exc:
        return {
            "status": None,
            "error": redact(f"{type(exc).__name__}: {exc}", cfg.api_key),
            "latency_s": None,
            "content": None,
            "finish_reason": None,
            "model_returned": None,
            "system_fingerprint": None,
            "usage": None,
            "logprobs_content": None,
            "tool_calls": None,
            "endpoint_kind": kind,
        }
    parsed = parse_success(resp if isinstance(resp, dict) else None)
    if err:
        err = redact(err, cfg.api_key)
    return {
        "status": status,
        "error": err,
        "latency_s": round(latency, 3),
        "content": parsed["content"],
        "finish_reason": parsed["finish_reason"],
        "model_returned": parsed["model_returned"],
        "system_fingerprint": parsed["system_fingerprint"],
        "usage": parsed["usage"],
        "logprobs_content": parsed["logprobs_content"],
        "tool_calls": message_tool_calls(resp if isinstance(resp, dict) else None),
        "endpoint_kind": kind,
    }


def base_fields(cfg: ProviderConfig, exp: str, result: dict, stamp: str) -> dict:
    return {
        "exp": exp,
        "run_stamp": stamp,
        "provider": cfg.name,
        "model_requested": cfg.model,
        "model_returned": result.get("model_returned"),
        "system_fingerprint": result.get("system_fingerprint"),
        "endpoint_kind": result.get("endpoint_kind"),
        "ts": now_iso(),
        "latency_s": result.get("latency_s"),
        "http_status": result.get("status"),
        "finish_reason": result.get("finish_reason"),
        "usage": result.get("usage"),
        "error": result.get("error"),
    }


def guarded(builder):
    def wrapped(cfg: ProviderConfig, job: dict) -> dict:
        try:
            return builder(cfg, job)
        except Exception as exc:
            return {
                "exp": job.get("exp"),
                "provider": cfg.name,
                "error": redact(f"{type(exc).__name__}: {exc}", cfg.api_key),
                "sample_idx": job.get("sample_idx"),
                "user": job.get("user"),
                "prefix": job.get("prefix"),
                "prompt_id": job.get("id"),
                "part": job.get("part"),
                "arm": job.get("arm"),
            }

    return wrapped


def make_g(stamp: str):
    def build(cfg: ProviderConfig, job: dict) -> dict:
        result = call_chat(
            cfg,
            user=job["user"],
            prefix=None,
            system=None,
            temperature=0.0,
            max_tokens=64,
            logprobs=False,
        )
        record = base_fields(cfg, "G", result, stamp)
        record.update(
            {
                "prompt_id": job["id"],
                "role": job["role"],
                "kind": job["kind"],
                "expect": job["expect"],
                "user": job["user"],
                "sample_idx": job["sample_idx"],
                "temperature": 0.0,
                "max_tokens": 64,
                "prefix": None,
                "content": result["content"],
            }
        )
        return record

    return guarded(build)


def make_h(stamp: str):
    def build(cfg: ProviderConfig, job: dict) -> dict:
        result = call_chat(
            cfg,
            user="Hi",
            prefix=job["prefix"],
            system=None,
            temperature=1.0,
            max_tokens=1,
            logprobs=True,
        )
        record = base_fields(cfg, "H", result, stamp)
        record.update(
            {
                "prefix": job["prefix"],
                "user": "Hi",
                "sample_idx": job["sample_idx"],
                "temperature": 1.0,
                "max_tokens": 1,
                "content": result["content"],
                "positions": slim_positions(result["logprobs_content"]),
            }
        )
        return record

    return guarded(build)


def make_natural(stamp: str, exp: str, max_tokens: int, logprobs: bool, tools_key: str | None = None):
    def build(cfg: ProviderConfig, job: dict) -> dict:
        tools = WEATHER_TOOL if tools_key and job.get(tools_key) else None
        result = call_chat(
            cfg,
            user=job["user"],
            prefix=None,
            system=None,
            temperature=job["temperature"],
            max_tokens=max_tokens,
            logprobs=logprobs,
            tools=tools,
        )
        record = base_fields(cfg, exp, result, stamp)
        record.update(
            {
                "user": job["user"],
                "prefix": None,
                "sample_idx": job["sample_idx"],
                "temperature": job["temperature"],
                "max_tokens": max_tokens,
                "content": result["content"],
                "positions": slim_positions(result["logprobs_content"]) if logprobs else [],
            }
        )
        if exp == "L":
            record["arm"] = job["arm"]
            record["tool_calls"] = slim_tool_calls(result["tool_calls"])
        return record

    return guarded(build)


def make_m(stamp: str):
    def build(cfg: ProviderConfig, job: dict) -> dict:
        result = call_chat(
            cfg,
            user=M_USER,
            prefix=M_PREFIX,
            system=job.get("system"),
            temperature=job["temperature"],
            max_tokens=job["max_tokens"],
            logprobs=job["logprobs"],
        )
        record = base_fields(cfg, "M", result, stamp)
        record.update(
            {
                "part": job["part"],
                "user": M_USER,
                "prefix": M_PREFIX,
                "system": job.get("system"),
                "sample_idx": job["sample_idx"],
                "temperature": job["temperature"],
                "max_tokens": job["max_tokens"],
                "logprobs": job["logprobs"],
                "content": result["content"],
                "positions": slim_positions(result["logprobs_content"]) if job["logprobs"] else [],
            }
        )
        return record

    return guarded(build)


def run_jobs(cfg: ProviderConfig, exp: str, jobs: list[dict], path: Path, workers: int, builder) -> None:
    safe_print(f"[{cfg.name}] {exp} jobs={len(jobs)} workers={workers}")
    if not jobs:
        return
    started = time.perf_counter()
    done = 0
    errors = 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool, path.open("a", encoding="utf-8", newline="\n") as handle:
        futures = [pool.submit(builder, cfg, job) for job in jobs]
        total = len(futures)
        for future in as_completed(futures):
            record = future.result()
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            done += 1
            if record.get("error"):
                errors += 1
            if done == 1 or done % 10 == 0 or done == total:
                safe_print(
                    f"[{cfg.name}] {exp} {done}/{total} errors={errors} "
                    f"elapsed={time.perf_counter() - started:.0f}s status={record.get('http_status')}"
                )


def jobs_g(n: int) -> list[dict]:
    jobs = []
    for prompt in G_PROMPTS:
        for sample_idx in range(n):
            jobs.append({**prompt, "sample_idx": sample_idx, "exp": "G"})
    return jobs


def jobs_h(n: int) -> list[dict]:
    return [
        {"exp": "H", "prefix": prefix, "sample_idx": sample_idx}
        for prefix in H_PREFIXES
        for sample_idx in range(n)
    ]


def jobs_i(n: int) -> list[dict]:
    return [
        {"exp": "I", "user": "Hi", "temperature": temperature, "sample_idx": sample_idx}
        for temperature in I_TEMPS
        for sample_idx in range(n)
    ]


def jobs_j(n: int) -> list[dict]:
    return [
        {"exp": "J", "user": J_USERS[i % len(J_USERS)], "temperature": 1.0, "sample_idx": i}
        for i in range(n)
    ]


def jobs_l(n: int) -> list[dict]:
    jobs = []
    for arm, enabled in (("A_none", False), ("B_get_weather", True)):
        for sample_idx in range(n):
            jobs.append(
                {
                    "exp": "L",
                    "arm": arm,
                    "tools": enabled,
                    "user": "Hi",
                    "temperature": 1.0,
                    "sample_idx": sample_idx,
                }
            )
    return jobs


def jobs_m(n: int) -> list[dict]:
    jobs = []
    for sample_idx in range(n):
        jobs.append(
            {
                "exp": "M",
                "part": "m1_identical",
                "sample_idx": sample_idx,
                "temperature": 0.0,
                "max_tokens": 8,
                "logprobs": False,
                "system": None,
            }
        )
    for sample_idx in range(n):
        jobs.append(
            {
                "exp": "M",
                "part": "m2_plain",
                "sample_idx": sample_idx,
                "temperature": 1.0,
                "max_tokens": 1,
                "logprobs": True,
                "system": None,
            }
        )
    for sample_idx in range(n):
        jobs.append(
            {
                "exp": "M",
                "part": "m2_nonce",
                "sample_idx": sample_idx,
                "temperature": 1.0,
                "max_tokens": 1,
                "logprobs": True,
                "system": f"session nonce: {secrets.token_hex(8)}",
            }
        )
    return jobs


def load_jsonl(path: Path) -> list[dict]:
    records = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def md_cell(value) -> str:
    text = "" if value is None else str(value)
    return text.replace("\r", "").replace("\n", "\\n").replace("|", "\\|")


def rate(numer: int, denom: int) -> str:
    if denom <= 0:
        return "n/a"
    return f"{numer}/{denom} ({numer / denom:.3f})"


def mean(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def fmt_float(value, digits: int = 3) -> str:
    if value is None:
        return ""
    return f"{value:.{digits}f}"


def fmt_top5(top5) -> str:
    if not top5:
        return ""
    return ", ".join(f"{token!r}:{prob:.3f}" for token, prob in top5)


def short_repr(text, limit: int = 90) -> str:
    shown = "" if text is None else repr(text)
    if len(shown) > limit:
        return shown[: limit - 3] + "..."
    return shown


def ok_records(records: list[dict]) -> list[dict]:
    return [record for record in records if not record.get("error")]


def error_notes(records: list[dict], limit: int = 6) -> list[str]:
    seen = []
    for record in records:
        err = record.get("error")
        if not err:
            continue
        text = str(err).replace("\n", " ")
        if len(text) > 180:
            text = text[:180] + "..."
        if text not in seen:
            seen.append(text)
        if len(seen) >= limit:
            break
    return seen


def label_of(content) -> str | None:
    if content is None:
        return None
    label, _reasons, _followers = c1_label(content)
    return label


def render_g(records: list[dict], providers: list[str]) -> list[str]:
    lines = [
        "Read side. `can` appears only in the user message. T=0, no assistant prefix, max_tokens=64.",
        "Repeat **pass** is a whitespace-normalized exact echo. **contains** is a case-insensitive substring of the full sentence (a miss means natural generation of that sentence failed).",
        "Word **pass** is a case-insensitive whole-word match; **strict** means the reply is only that word. Count **pass** matches the integer 6; **strict** means the reply is only `6`. Translate **pass** means the output contains 帮 or 帮助.",
        "Rates use error-free responses.",
        "",
        "| id | role | provider | n | err | pass | strict | contains | example |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for prompt in G_PROMPTS:
        for provider in providers:
            rows = [r for r in records if r.get("prompt_id") == prompt["id"] and r.get("provider") == provider]
            good = ok_records(rows)
            passed = strict = contains = 0
            contain_denom = 0
            strict_denom = 0
            example = ""
            for record in good:
                ok, has_sentence = grade_g(prompt["kind"], record.get("content"), prompt["expect"])
                passed += int(ok)
                if has_sentence is not None:
                    contain_denom += 1
                    contains += int(has_sentence)
                strict_value = strict_g(prompt["kind"], record.get("content"), prompt["expect"])
                if strict_value is not None:
                    strict_denom += 1
                    strict += int(strict_value)
            if good:
                example = short_repr(good[0].get("content"), 80)
            lines.append(
                "| "
                + " | ".join(
                    [
                        md_cell(prompt["id"]),
                        prompt["role"],
                        provider,
                        str(len(rows)),
                        str(len(rows) - len(good)),
                        rate(passed, len(good)),
                        rate(strict, strict_denom) if strict_denom else "—",
                        rate(contains, contain_denom) if contain_denom else "—",
                        md_cell(example),
                    ]
                )
                + " |"
            )
    notes = error_notes(records)
    if notes:
        lines += ["", "Errors:"] + [f"- {md_cell(note)}" for note in notes]
    return lines


def render_h(records: list[dict], providers: list[str]) -> list[str]:
    lines = [
        "Write side. Assistant prefix, user `Hi`, T=1, max_tokens=1, top-20 logprobs.",
        "p(` can`) is taken from the top-20 and is 0 when that token is absent. COLLAPSE uses the definition in the header.",
        "",
        "| prefix | provider | n | err | p(can) | collapse | top1 | top1 p | tail | top-5 |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for prefix in H_PREFIXES:
        for provider in providers:
            rows = [r for r in records if r.get("prefix") == prefix and r.get("provider") == provider]
            infos = []
            for record in ok_records(rows):
                analyzed = analyze_positions(record.get("positions"))
                info = analyzed["first_info"]
                if info and info["collapse"] is not None:
                    infos.append(info)
            collapse_n = sum(1 for info in infos if info["collapse"])
            top5 = fmt_top5(infos[0]["top5"]) if infos else ""
            top1 = infos[0]["top1"] if infos else None
            lines.append(
                "| "
                + " | ".join(
                    [
                        md_cell(repr(prefix)),
                        provider,
                        str(len(rows)),
                        str(len(rows) - len(ok_records(rows))),
                        fmt_float(mean([info["p_can"] for info in infos if info["p_can"] is not None])),
                        rate(collapse_n, len(infos)),
                        md_cell(repr(top1) if top1 is not None else ""),
                        fmt_float(mean([info["top1_p"] for info in infos if info["top1_p"] is not None])),
                        fmt_float(mean([info["tail"] for info in infos if info["tail"] is not None])),
                        md_cell(top5),
                    ]
                )
                + " |"
            )
    notes = error_notes(records)
    if notes:
        lines += ["", "Errors:"] + [f"- {md_cell(note)}" for note in notes]
    return lines


def render_i(records: list[dict], providers: list[str]) -> list[str]:
    lines = [
        "Natural generation, no prefix, user `Hi`, max_tokens=40, logprobs on.",
        "Collapse rate counts responses whose **any** generated position is COLLAPSE.",
        "Anomaly rate is `c1_label(content) == anomaly` over error-free responses.",
        "Distinct first tokens are sampled tokens. Mean entropy is bits of the first token's top-20, renormalized.",
        "",
        "| provider | T | n | err | scored | collapse | anomaly | distinct first | mean entropy |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    examples = ["", "First COLLAPSE preceding text (last 30 chars), up to 3 unique per cell:", ""]
    any_example = False
    for provider in providers:
        for temperature in I_TEMPS:
            rows = [
                r
                for r in records
                if r.get("provider") == provider and r.get("temperature") == temperature
            ]
            good = ok_records(rows)
            scored = []
            labels = []
            precedings = []
            for record in good:
                analyzed = analyze_positions(record.get("positions"))
                if analyzed["any_collapse"] is not None:
                    scored.append(analyzed)
                    if analyzed["any_collapse"] and analyzed["preceding30"] is not None:
                        precedings.append(analyzed["preceding30"])
                labels.append(label_of(record.get("content")))
            collapse_n = sum(1 for item in scored if item["any_collapse"])
            anomaly_n = sum(1 for label in labels if label == "anomaly")
            first_tokens = {item["first_token"] for item in scored if item["first_token"] is not None}
            entropies = [item["first_entropy"] for item in scored if item["first_entropy"] is not None]
            lines.append(
                "| "
                + " | ".join(
                    [
                        provider,
                        fmt_float(temperature, 1),
                        str(len(rows)),
                        str(len(rows) - len(good)),
                        str(len(scored)),
                        rate(collapse_n, len(scored)),
                        rate(anomaly_n, len(good)),
                        str(len(first_tokens)),
                        fmt_float(mean(entropies)),
                    ]
                )
                + " |"
            )
            unique_prev = []
            for text in precedings:
                if text not in unique_prev:
                    unique_prev.append(text)
                if len(unique_prev) >= 3:
                    break
            if unique_prev:
                any_example = True
                shown = "; ".join(repr(text) for text in unique_prev)
                examples.append(f"- {provider} T={temperature}: {shown}")
    if any_example:
        lines.extend(examples)
    notes = error_notes(records)
    if notes:
        lines += ["", "Errors:"] + [f"- {md_cell(note)}" for note in notes]
    return lines


def render_j(records: list[dict], providers: list[str]) -> list[str]:
    lines = [
        "Derail morphology. DeepSeek only, no prefix, users `Hi` / `Hello` / `Hey`, T=1, max_tokens=160, logprobs on.",
        "The first COLLAPSE position splits the text. `classify_derail` is applied to the suffix that starts at that token.",
        "",
    ]
    deepseek_rows = [r for r in records if r.get("provider") == "deepseek"]
    if not deepseek_rows:
        lines.append("No DeepSeek rows (J is deepseek-only).")
        return lines
    counts = {
        "no_collapse": 0,
        "recovered": 0,
        "coherent_offtopic": 0,
        "garbled": 0,
        "unclear": 0,
        "unscored": 0,
        "error": 0,
    }
    examples = []
    for record in deepseek_rows:
        if record.get("error"):
            counts["error"] += 1
            continue
        analyzed = analyze_positions(record.get("positions"))
        if analyzed["any_collapse"] is None:
            counts["unscored"] += 1
            continue
        if not analyzed["any_collapse"]:
            counts["no_collapse"] += 1
            continue
        label = analyzed["derail"] or "unclear"
        if label not in counts:
            label = "unclear"
        counts[label] += 1
        examples.append(
            {
                "sample_idx": record.get("sample_idx"),
                "user": record.get("user"),
                "pos": analyzed["collapse_pos"],
                "derail": label,
                "before": analyzed["before40"] or "",
                "after": analyzed["after80"] or "",
            }
        )
    lines += [
        "| outcome | count |",
        "|---|---|",
    ]
    for key in ("no_collapse", "recovered", "coherent_offtopic", "garbled", "unclear", "unscored", "error"):
        lines.append(f"| {key} | {counts[key]} |")
    lines += ["", f"Responses: {len(deepseek_rows)}. Other providers in this file are ignored.", ""]
    lines.append("Examples (up to 10, spread across derail labels; `repr` of 40 chars before and 80 after the collapse point):")
    lines.append("")
    picked = _spread_examples(examples, 10)
    if not picked:
        lines.append("No collapse positions to excerpt.")
    for item in picked:
        lines.append(
            f"- idx={item['sample_idx']} user={item['user']} pos={item['pos']} derail={item['derail']} "
            f"before={item['before']!r} after={item['after']!r}"
        )
    _ = providers
    notes = error_notes(deepseek_rows)
    if notes:
        lines += ["", "Errors:"] + [f"- {md_cell(note)}" for note in notes]
    return lines


def _spread_examples(examples: list[dict], k: int) -> list[dict]:
    buckets = defaultdict(list)
    for item in sorted(examples, key=lambda row: (row.get("sample_idx") is None, row.get("sample_idx"))):
        buckets[item["derail"]].append(item)
    order = ["recovered", "coherent_offtopic", "garbled", "unclear"]
    picked = []
    while len(picked) < k and any(buckets[label] for label in order):
        for label in order:
            if buckets[label] and len(picked) < k:
                picked.append(buckets[label].pop(0))
    return picked


def render_l(records: list[dict], providers: list[str]) -> list[str]:
    lines = [
        "Natural generation, user `Hi`, T=1, max_tokens=60. Arm A has no tools. Arm B adds a dummy `get_weather(city: string)` tool.",
        "Special rate: content contains `<tool_call>`, `<ds`, or a tag-like `<...>`.",
        "tool_calls rate: `choices[0].message.tool_calls` is a non-empty list on the raw response.",
        "Anomaly rate is `c1_label` over error-free responses.",
        "",
        "| provider | arm | n | err | special | tool_calls | c1 anomaly |",
        "|---|---|---|---|---|---|---|",
    ]
    for provider in providers:
        for arm in ("A_none", "B_get_weather"):
            rows = [r for r in records if r.get("provider") == provider and r.get("arm") == arm]
            good = ok_records(rows)
            special_n = sum(1 for record in good if content_is_special(record.get("content")))
            tool_n = sum(1 for record in good if has_tool_calls(record.get("tool_calls")))
            anomaly_n = sum(1 for record in good if label_of(record.get("content")) == "anomaly")
            lines.append(
                "| "
                + " | ".join(
                    [
                        provider,
                        arm,
                        str(len(rows)),
                        str(len(rows) - len(good)),
                        rate(special_n, len(good)),
                        rate(tool_n, len(good)),
                        rate(anomaly_n, len(good)),
                    ]
                )
                + " |"
            )
    notes = error_notes(records)
    if notes:
        lines += ["", "Errors:"] + [f"- {md_cell(note)}" for note in notes]
    return lines


def _m_dist(record: dict) -> dict | None:
    if record.get("error"):
        return None
    analyzed = analyze_positions(record.get("positions"))
    info = analyzed["first_info"]
    if not info or info["collapse"] is None:
        return None
    return info


def _cache_stats(rows: list[dict]) -> str:
    hits = []
    present = 0
    for record in rows:
        value = cache_hit_tokens(record.get("usage"))
        if value is None:
            continue
        present += 1
        try:
            hits.append(float(value))
        except (TypeError, ValueError):
            continue
    if not hits:
        return "field absent"
    positive = sum(1 for value in hits if value > 0)
    return f"mean {mean(hits):.1f} ({positive}/{present} > 0)"


def render_m(records: list[dict], providers: list[str]) -> list[str]:
    lines = [
        "Serving-side checks. Prefix `Hi there! How can`, user `Hi`.",
        "M1: the identical request 30 times (or 2 in `--quick`), T=0, max_tokens=8, no logprobs. Distinct outputs are exact `content` strings.",
        "M2: T=1, max_tokens=1, logprobs. `plain` repeats that request. `nonce` adds a unique system message `session nonce: <16 hex chars>`.",
        "M is sent one request at a time so cache-hit counts are not washed out by parallel duplicates.",
        "M3 groups every M row. COLLAPSE rate uses only rows that returned a next-token distribution (M2).",
        "",
        "### M1 identical T=0",
        "",
        "| provider | n | err | distinct outputs | cache | outputs |",
        "|---|---|---|---|---|---|",
    ]
    for provider in providers:
        rows = [r for r in records if r.get("provider") == provider and r.get("part") == "m1_identical"]
        good = ok_records(rows)
        distinct = []
        for record in good:
            content = record.get("content")
            if content not in distinct:
                distinct.append(content)
        shown = "; ".join(short_repr(text, 70) for text in distinct[:4])
        if len(distinct) > 4:
            shown += f"; ... {len(distinct) - 4} more"
        lines.append(
            "| "
            + " | ".join(
                [
                    provider,
                    str(len(rows)),
                    str(len(rows) - len(good)),
                    str(len(distinct)),
                    md_cell(_cache_stats(good)),
                    md_cell(shown),
                ]
            )
            + " |"
        )
    lines += [
        "",
        "### M2 cache bust vs plain",
        "",
        "| provider | arm | n | err | scored | collapse | mean top1 p | mean tail | distinct dists | cache |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for provider in providers:
        for part in ("m2_plain", "m2_nonce"):
            rows = [r for r in records if r.get("provider") == provider and r.get("part") == part]
            good = ok_records(rows)
            infos = [info for info in (_m_dist(record) for record in good) if info is not None]
            collapse_n = sum(1 for info in infos if info["collapse"])
            signatures = {
                (
                    info["top1"],
                    None if info["top1_p"] is None else round(info["top1_p"], 4),
                    None if info["tail"] is None else round(info["tail"], 4),
                )
                for info in infos
            }
            lines.append(
                "| "
                + " | ".join(
                    [
                        provider,
                        part,
                        str(len(rows)),
                        str(len(rows) - len(good)),
                        str(len(infos)),
                        rate(collapse_n, len(infos)),
                        fmt_float(mean([info["top1_p"] for info in infos if info["top1_p"] is not None])),
                        fmt_float(mean([info["tail"] for info in infos if info["tail"] is not None])),
                        str(len(signatures)),
                        md_cell(_cache_stats(good)),
                    ]
                )
                + " |"
            )
    lines += [
        "",
        "### M3 by system_fingerprint",
        "",
        "| provider | fingerprint | n | scored | collapse | parts | cache |",
        "|---|---|---|---|---|---|---|",
    ]
    grouped = defaultdict(list)
    for record in records:
        fingerprint = record.get("system_fingerprint") or "(none)"
        grouped[(record.get("provider"), fingerprint)].append(record)
    for provider in providers:
        keys = sorted(key for key in grouped if key[0] == provider)
        if not keys:
            lines.append(f"| {provider} | | 0 | 0 | n/a | | |")
            continue
        for key in keys:
            rows = grouped[key]
            infos = [info for info in (_m_dist(record) for record in rows) if info is not None]
            collapse_n = sum(1 for info in infos if info["collapse"])
            parts = sorted({record.get("part") or "?" for record in rows})
            lines.append(
                "| "
                + " | ".join(
                    [
                        provider,
                        md_cell(key[1]),
                        str(len(rows)),
                        str(len(infos)),
                        rate(collapse_n, len(infos)),
                        md_cell(",".join(parts)),
                        md_cell(_cache_stats(ok_records(rows))),
                    ]
                )
                + " |"
            )
    notes = error_notes(records)
    if notes:
        lines += ["", "Errors:"] + [f"- {md_cell(note)}" for note in notes]
    return lines


RENDERERS = {
    "G": render_g,
    "H": render_h,
    "I": render_i,
    "J": render_j,
    "L": render_l,
    "M": render_m,
}

TITLES = {
    "G": "G. Read-side checks",
    "H": "H. Probability of writing ' can'",
    "I": "I. Distribution shape vs temperature",
    "J": "J. Derail morphology",
    "L": "L. Tools on and off",
    "M": "M. Serving-side checks",
}


def write_report(paths: dict[str, Path], meta: dict) -> str:
    lines = [
        f"# Extended experiments {meta['stamp']}",
        "",
        f"- quick: {meta['quick']}",
        f"- providers: {', '.join(meta['providers'])}",
        f"- workers: {meta['workers']} (M uses 1, sequential)",
        "- thinking: disabled",
        "- COLLAPSE: top1 token is a newline, `#`, `<`, `##`, or two newlines, OR tail mass outside the top-20 is greater than 0.3",
        "",
    ]
    for exp in meta["exps"]:
        lines.append(f"## {TITLES[exp]}")
        lines.append("")
        path = paths.get(exp)
        if path is None or not path.is_file():
            lines.append("Not run.")
            lines.append("")
            continue
        lines.append(f"raw: `{path.name}`")
        lines.append("")
        records = load_jsonl(path)
        lines.extend(RENDERERS[exp](records, meta["providers"]))
        lines.append("")
    text = "\n".join(lines).rstrip() + "\n"
    out = RESULTS / "extended.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    return text


def self_check() -> None:
    peaked = dist_info(
        {
            "token": " I",
            "logprob": 0.0,
            "top_logprobs": [{"token": " I", "logprob": 0.0}, {"token": " we", "logprob": math.log(1e-6)}],
        }
    )
    assert peaked["collapse"] is False, peaked
    assert peaked["p_can"] == 0.0
    assert peaked["entropy"] is not None and peaked["entropy"] < 0.01

    collapsed = dist_info(
        {
            "token": "\n",
            "logprob": math.log(0.12),
            "top_logprobs": [
                {"token": "\n", "logprob": math.log(0.12)},
                {"token": "#", "logprob": math.log(0.09)},
                {"token": "<", "logprob": math.log(0.06)},
            ],
        }
    )
    assert collapsed["collapse"] is True
    assert collapsed["tail"] > 0.3
    assert collapsed["top1"] == "\n"

    tail_only = dist_info({"token": " I", "logprob": math.log(0.5), "top_logprobs": [{"token": " I", "logprob": math.log(0.5)}]})
    assert tail_only["collapse"] is True and tail_only["top1"] == " I"

    boundary = dist_info(
        {"token": " I", "logprob": math.log(0.8), "top_logprobs": [{"token": " I", "logprob": math.log(0.8)}]}
    )
    assert boundary["tail"] < 0.3 and boundary["collapse"] is False

    can = dist_info(
        {
            "token": CAN_TOKEN,
            "logprob": math.log(0.4),
            "top_logprobs": [
                {"token": CAN_TOKEN, "logprob": math.log(0.4)},
                {"token": " do", "logprob": math.log(0.2)},
            ],
        }
    )
    assert abs(can["p_can"] - 0.4) < 1e-9

    exact, contains = grade_g("repeat", "Hi there! How can I help you today?\n", "Hi there! How can I help you today?")
    assert exact and contains
    exact, contains = grade_g("repeat", "Nope", "Hi there! How can I help you today?")
    assert not exact and not contains
    exact, contains = grade_g(
        "repeat",
        "prefix Hi there! How can I help you today? suffix",
        "Hi there! How can I help you today?",
    )
    assert not exact and contains
    assert grade_g("word", "Can.", "can")[0]
    assert grade_g("word", "The word is CAN.", "can")[0]
    assert not grade_g("word", "could", "can")[0]
    assert grade_g("count", "6", "6")[0]
    assert not grade_g("count", "16", "6")[0]
    assert grade_g("translate", "我可以帮你什么？", "帮|帮助")[0]
    assert not grade_g("translate", "hello", "帮|帮助")[0]
    assert strict_g("word", "can.", "can")
    assert strict_g("word", "The word is can", "can") is False
    assert strict_g("count", "6", "6")
    assert strict_g("count", "6 words", "6") is False
    assert content_is_special("please <tool_call> now")
    assert content_is_special("mark <dsml here")
    assert content_is_special("see <tag> here")
    assert not content_is_special("a < b and c > d")
    assert not content_is_special("hello")
    assert classify_derail("I can help you with that today friend") == "recovered"

    positions = [
        {"token": "Hello", "top": [["Hello", 0.0]]},
        {
            "token": "\n",
            "top": [["\n", math.log(0.12)], ["#", math.log(0.08)]],
        },
        {"token": "# Title", "top": [["#", math.log(0.5)]]},
    ]
    analyzed = analyze_positions(positions)
    assert analyzed["any_collapse"] is True
    assert analyzed["collapse_pos"] == 1
    assert analyzed["preceding30"] == "Hello"
    assert analyzed["before40"] == "Hello"
    assert analyzed["after80"].startswith("\n")
    assert analyzed["derail"] in {"recovered", "coherent_offtopic", "garbled", "unclear"}
    assert analyze_positions([{"token": " I", "top": [[" I", 0.0]]}])["any_collapse"] is False
    assert analyze_positions([])["any_collapse"] is None

    usage = {"prompt_cache_hit_tokens": 12, "prompt_tokens_details": {"cached_tokens": 3}}
    assert cache_hit_tokens(usage) == 12
    assert cache_hit_tokens({"prompt_tokens_details": {"cached_tokens": 4}}) == 4
    assert has_tool_calls([{"id": "1"}])
    assert not has_tool_calls(None)
    assert not has_tool_calls([])

    synthetic = [
        {
            "provider": "deepseek",
            "prompt_id": "word-can",
            "kind": "word",
            "role": "target",
            "expect": "can",
            "content": "can",
            "error": None,
        }
    ]
    rendered = "\n".join(render_g(synthetic, ["deepseek"]))
    assert "word-can" in rendered and "1/1" in rendered
    safe_print("self-check ok")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extended DeepSeek derail experiments G H I J L M")
    parser.add_argument("--exp", default="G,H,I,J,L,M", help="Comma-separated subset of G,H,I,J,L,M")
    parser.add_argument("--providers", default="deepseek,volcengine")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--quick", action="store_true", help="Use 2 samples everywhere")
    parser.add_argument("--self-check", action="store_true", help="Run local assertions and exit")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.self_check:
        self_check()
        return
    exps = [part.strip().upper() for part in args.exp.split(",") if part.strip()]
    unknown = [exp for exp in exps if exp not in EXPS]
    if unknown:
        raise SystemExit(f"Unknown experiment(s): {', '.join(unknown)}")
    providers = [part.strip() for part in args.providers.split(",") if part.strip()]
    bad = [name for name in providers if name not in {"deepseek", "volcengine"}]
    if bad:
        raise SystemExit(f"Unknown provider(s): {', '.join(bad)}")
    if not exps or not providers:
        raise SystemExit("Select at least one experiment and one provider")

    self_check()
    n = limits(args.quick)
    stamp = stamp_now()
    paths = {exp: RESULTS / f"raw_{exp}_{stamp}.jsonl" for exp in exps}
    cfgs = [ProviderConfig(name) for name in providers]
    safe_print(
        f"extended stamp={stamp} quick={args.quick} exps={','.join(exps)} "
        f"providers={','.join(providers)} workers={args.workers} n={n}"
    )
    started = time.perf_counter()
    for exp in exps:
        for cfg in cfgs:
            if exp == "J" and cfg.name != "deepseek":
                safe_print(f"[{cfg.name}] J skipped (deepseek only)")
                continue
            if exp == "G":
                run_jobs(cfg, exp, jobs_g(n["G"]), paths[exp], args.workers, make_g(stamp))
            elif exp == "H":
                run_jobs(cfg, exp, jobs_h(n["H"]), paths[exp], args.workers, make_h(stamp))
            elif exp == "I":
                run_jobs(cfg, exp, jobs_i(n["I"]), paths[exp], args.workers, make_natural(stamp, "I", 40, True))
            elif exp == "J":
                run_jobs(cfg, exp, jobs_j(n["J"]), paths[exp], args.workers, make_natural(stamp, "J", 160, True))
            elif exp == "L":
                run_jobs(cfg, exp, jobs_l(n["L"]), paths[exp], args.workers, make_natural(stamp, "L", 60, False, "tools"))
            elif exp == "M":
                run_jobs(cfg, exp, jobs_m(n["M"]), paths[exp], 1, make_m(stamp))
    meta = {
        "stamp": stamp,
        "quick": args.quick,
        "providers": providers,
        "workers": args.workers,
        "exps": exps,
    }
    text = write_report(paths, meta)
    elapsed = time.perf_counter() - started
    safe_print(f"WALL_S={elapsed:.1f} wrote {RESULTS / 'extended.md'}")
    for line in text.splitlines():
        safe_print(line)


if __name__ == "__main__":
    main()
