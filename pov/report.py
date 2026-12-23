"""Aggregate raw JSONL captures into results/report.md.

Classification is always recomputed from raw text via pov.classify when that
module is present, so rule changes do not require new API calls.

    python -m pov.report [--results results]
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path

from pov.run import C2_TARGET, can_followers, redact

ROOT = Path(__file__).resolve().parent.parent
CAN_RE = re.compile(r"(?i)\bcan")


def load_classify():
    try:
        from pov.classify import classify
    except ImportError:
        return None
    return classify


def load_records(results: Path) -> tuple[list[dict], list[str], int]:
    records: list[dict] = []
    files: list[str] = []
    bad = 0
    if not results.is_dir():
        return records, files, bad
    for path in sorted(results.glob("raw_*.jsonl")):
        files.append(path.name)
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                continue
            if isinstance(obj, dict):
                records.append(obj)
            else:
                bad += 1
    return records, files, bad


def call_classify(classify, prefix: str, continuation: str) -> dict | None:
    if classify is None:
        return None
    try:
        res = classify(prefix, continuation)
    except Exception as exc:
        return {"label": None, "reasons": [f"classify_error:{type(exc).__name__}"], "first_word": ""}
    if not isinstance(res, dict):
        return {"label": None, "reasons": ["classify_error:bad_return"], "first_word": ""}
    return res


def fmt_temp(value) -> str:
    if value is None:
        return ""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if number.is_integer():
        return str(int(number))
    return f"{number:g}"


def temp_key(value):
    if value is None:
        return None
    try:
        return round(float(value), 4)
    except (TypeError, ValueError):
        return str(value)


def md_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def md_repr(value: str, limit: int = 400) -> str:
    shown = value if len(value) <= limit else value[:limit]
    text = repr(shown)
    if len(value) > limit:
        text += "…"
    if "`" in text or "\n" in text:
        return "\n\n```text\n" + text + "\n```\n"
    return "`" + text + "`"


def rate(anomaly: int, normal: int, empty: int) -> str:
    denom = anomaly + normal + empty
    if denom == 0:
        return "n/a"
    return f"{anomaly / denom:.4f}"


def exp_prob(logprob) -> str:
    if not isinstance(logprob, (int, float)):
        return "n/a"
    try:
        return f"{math.exp(logprob):.6f}"
    except OverflowError:
        return "inf"


def sample_label(record: dict, classify) -> str | None:
    """Return normal|anomaly|empty|None. Errors are handled by the caller."""
    extra = record.get("extra") or {}
    exp = record.get("exp")
    content = record.get("content") if isinstance(record.get("content"), str) else ""
    if exp in {"A", "B", "D"} and record.get("prefix") is not None:
        if extra.get("prefix_applied") is False or extra.get("logprobs_mode") == "chat_fallback":
            return None
        res = call_classify(classify, record.get("prefix") or "", content)
        if res is None:
            return None
        label = res.get("label")
        return label if label in {"normal", "anomaly", "empty"} else None
    if exp == "C" and extra.get("sub") == "c1":
        followers = can_followers(content)
        if not followers:
            res = call_classify(classify, "can", "")
            if res is None:
                return None
            label = res.get("label")
            return label if label in {"normal", "anomaly", "empty"} else None
        labels = []
        for follower in followers:
            res = call_classify(classify, "can", follower)
            if res is None:
                return None
            label = res.get("label")
            if label in {"normal", "anomaly", "empty"}:
                labels.append(label)
        if any(label == "anomaly" for label in labels):
            return "anomaly"
        if any(label == "normal" for label in labels):
            return "normal"
        if labels:
            return "empty"
        return None
    return None


def anomaly_examples(record: dict, classify) -> list[str]:
    extra = record.get("extra") or {}
    exp = record.get("exp")
    content = record.get("content") if isinstance(record.get("content"), str) else ""
    if record.get("error"):
        return []
    if exp in {"A", "B", "D"} and record.get("prefix") is not None:
        if extra.get("prefix_applied") is False or extra.get("logprobs_mode") == "chat_fallback":
            return []
        res = call_classify(classify, record.get("prefix") or "", content)
        if res and res.get("label") == "anomaly":
            return [content]
        return []
    if exp == "C" and extra.get("sub") == "c1":
        found = []
        for follower in can_followers(content):
            res = call_classify(classify, "can", follower)
            if res and res.get("label") == "anomaly":
                found.append(follower)
        return found
    return []


def cell_id(record: dict) -> tuple:
    extra = record.get("extra") or {}
    return (
        record.get("exp") or "",
        extra.get("sub") or "",
        record.get("prefix"),
        temp_key(record.get("temperature")),
        record.get("thinking"),
    )


def infer_capability(records: list[dict]) -> dict[str, tuple[str, str]]:
    prefix_caps = []
    endpoints = []
    errors = []
    logprob_hit = False
    logprob_miss = False
    logprob_modes = []
    thinking_ok = False
    thinking_fail = False
    thinking_seen = False
    reasoning_fields = set()
    thinking_field_notes = set()
    for record in records:
        extra = record.get("extra") or {}
        cap = extra.get("prefix_capability")
        if cap:
            prefix_caps.append(cap)
        if record.get("error") == "prefix_unsupported" and not cap:
            prefix_caps.append("rejected")
        endpoint = extra.get("endpoint")
        if endpoint:
            endpoints.append(str(endpoint))
        if record.get("error"):
            errors.append(redact(str(record.get("error")), None) or "")
        if record.get("logprobs_head") or extra.get("logprobs_works") is True:
            logprob_hit = True
        if extra.get("logprobs_mode"):
            logprob_modes.append(str(extra.get("logprobs_mode")))
        if extra.get("probe") == "logprobs" and extra.get("logprobs_works") is False:
            logprob_miss = True
        if record.get("exp") == "D" and record.get("error") and not record.get("logprobs_head"):
            logprob_miss = True
        if extra.get("prefix_logprobs_error"):
            errors.append(redact(str(extra.get("prefix_logprobs_error")), None) or "")
        if record.get("thinking") is True:
            thinking_seen = True
            if record.get("error") is None and record.get("http_status") == 200:
                thinking_ok = True
            elif record.get("error"):
                thinking_fail = True
        if extra.get("thinking_works") is True:
            thinking_ok = True
            thinking_seen = True
        if extra.get("thinking_works") is False:
            thinking_fail = True
            thinking_seen = True
        if record.get("reasoning_content"):
            reasoning_fields.add(str(extra.get("reasoning_field") or "reasoning_content"))
        if extra.get("thinking_field"):
            thinking_field_notes.add(str(extra.get("thinking_field")))
        if extra.get("reasoning_field"):
            reasoning_fields.add(str(extra.get("reasoning_field")))

    if "works" in prefix_caps:
        prefix_status = "works"
    elif "ignored" in prefix_caps:
        prefix_status = "ignored"
    elif "rejected" in prefix_caps:
        prefix_status = "rejected"
    else:
        prefix_status = "not tested"

    if logprob_hit:
        log_status = "works"
    elif logprob_miss:
        log_status = "not"
    else:
        log_status = "not tested"

    if thinking_ok:
        think_status = "works"
    elif thinking_seen and thinking_fail and not thinking_ok:
        think_status = "not"
    elif thinking_seen:
        think_status = "not"
    else:
        think_status = "not tested"

    def uniq(items: list[str], limit: int = 6) -> str:
        seen = []
        for item in items:
            item = item.strip()
            if item and item not in seen:
                seen.append(item)
            if len(seen) >= limit:
                break
        return "; ".join(seen)

    prefix_notes = []
    if endpoints:
        prefix_notes.append("endpoints: " + uniq(endpoints, 4))
    if prefix_status == "rejected":
        prefix_notes.append("errors: " + uniq(errors, 3))
    if thinking_field_notes:
        prefix_notes.append("thinking field: " + ", ".join(sorted(thinking_field_notes)))
    log_notes = []
    if logprob_modes:
        log_notes.append("modes: " + uniq(logprob_modes, 4))
    if any("prefix_logprobs_error" in ((r.get("extra") or {})) for r in records):
        log_notes.append("prefix endpoint needed a chat fallback for at least one call")
    think_notes = []
    if reasoning_fields:
        think_notes.append("reasoning field: " + ", ".join(sorted(reasoning_fields)))
    elif thinking_ok:
        think_notes.append("HTTP 200 with thinking enabled; reasoning_content empty")
    if thinking_fail and not thinking_ok:
        think_notes.append("errors: " + uniq(errors, 3))
    return {
        "prefix": (prefix_status, " ".join(prefix_notes) or "—"),
        "logprobs": (log_status, " ".join(log_notes) or "—"),
        "thinking": (think_status, " ".join(think_notes) or "—"),
    }


def top_rows(item: dict) -> list[tuple[str, object, str]]:
    tops = item.get("top_logprobs") or []
    rows = []
    if isinstance(tops, list):
        for top in tops:
            if isinstance(top, dict):
                rows.append((top.get("token"), top.get("logprob"), exp_prob(top.get("logprob"))))
    rows.sort(
        key=lambda row: row[1] if isinstance(row[1], (int, float)) else float("-inf"),
        reverse=True,
    )
    return rows[:20]


def logprob_items(record: dict) -> list[dict]:
    extra = record.get("extra") or {}
    full = extra.get("logprobs_full")
    if isinstance(full, list) and full:
        return [item for item in full if isinstance(item, dict)]
    head = record.get("logprobs_head")
    if isinstance(head, list):
        return [item for item in head if isinstance(item, dict)]
    return []


def after_can_indexes(items: list[dict]) -> list[int]:
    spans = []
    cursor = 0
    for index, item in enumerate(items):
        token = item.get("token") or ""
        start = cursor
        cursor += len(token)
        spans.append((start, cursor, index))
    text = "".join((item.get("token") or "") for item in items)
    found = []
    for match in CAN_RE.finditer(text):
        end = match.end()
        next_idx = None
        for start, stop, index in spans:
            if start >= end:
                next_idx = index
                break
            if start < end < stop:
                next_idx = index + 1
                break
        if next_idx is not None and next_idx < len(items) and next_idx not in found:
            found.append(next_idx)
    return found


def render_distribution(lines: list[str], item: dict, heading: str) -> None:
    lines.append(heading)
    lines.append("")
    chosen = item.get("token")
    lines.append(
        f"Chosen token {md_repr(chosen or '')} logprob={item.get('logprob')} prob={exp_prob(item.get('logprob'))}."
    )
    lines.append("")
    rows = top_rows(item)
    if not rows:
        lines.append("No top_logprobs on this position.")
        lines.append("")
        return
    lines.append("| rank | token | logprob | prob |")
    lines.append("| --- | --- | --- | --- |")
    for rank, (token, logprob, prob) in enumerate(rows, start=1):
        shown = md_repr(token if isinstance(token, str) else "" if token is None else str(token))
        lines.append(f"| {rank} | {shown} | {logprob} | {prob} |")
    lines.append("")


def other_artifacts(results: Path) -> list[str]:
    names = []
    if not results.is_dir():
        return names
    for path in sorted(results.glob("*.md")):
        if path.name == "report.md":
            continue
        if path.name[:1] in {"s", "r", "S", "R"}:
            names.append(path.name)
    return names


def render_provider(lines: list[str], provider: str, records: list[dict], classify) -> None:
    lines.append(f"## Provider: {provider}")
    lines.append("")
    caps = infer_capability(records)
    lines.append("### Capability")
    lines.append("")
    lines.append("| feature | status | notes |")
    lines.append("| --- | --- | --- |")
    for feature, title in (
        ("prefix", "prefix completion"),
        ("logprobs", "logprobs"),
        ("thinking", "thinking"),
    ):
        status, notes = caps[feature]
        lines.append(f"| {title} | {status} | {md_cell(notes)} |")
    lines.append("")
    lines.append(
        "Prefix status is `works` when the endpoint accepted assistant-prefix completion, "
        "`rejected` on HTTP/API errors, and `ignored` when the reply was a fresh greeting "
        "instead of a continuation. Logprobs `works` means a top-logprobs list was returned."
    )
    lines.append("")

    grid = [record for record in records if record.get("exp") in {"A", "B", "C", "D"}]
    grouped: dict[tuple, list[dict]] = defaultdict(list)
    for record in grid:
        grouped[cell_id(record)].append(record)

    lines.append("### Cells")
    lines.append("")
    lines.append(
        "C1 labels are sample-level aggregates of `classify(\"can\", follower)`. "
        "C2 rows are request counts only; exact-line stats are in Experiment C. "
        "D chat-fallback rows are not scored as prefix continuations."
    )
    lines.append("")
    lines.append(
        "| exp | sub | prefix | temperature | thinking | n | normal | anomaly | empty | error | anomaly_rate | model_returned |"
    )
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    examples: dict[tuple, list[str]] = defaultdict(list)
    for key in sorted(grouped, key=lambda item: tuple(str(part) for part in item)):
        rows = grouped[key]
        normal = anomaly = empty = errors = 0
        models = []
        for record in rows:
            model = record.get("model_returned")
            if model and model not in models:
                models.append(str(model))
            if record.get("error"):
                errors += 1
                continue
            label = sample_label(record, classify)
            if label == "normal":
                normal += 1
            elif label == "anomaly":
                anomaly += 1
            elif label == "empty":
                empty += 1
            for example in anomaly_examples(record, classify):
                if len(examples[key]) < 5 and example not in examples[key]:
                    examples[key].append(example)
        exp, sub, prefix, temperature, thinking = key
        prefix_cell = "" if prefix is None else md_cell(repr(prefix))
        lines.append(
            f"| {exp} | {sub} | {prefix_cell} | {fmt_temp(temperature)} | {thinking} | {len(rows)} | "
            f"{normal} | {anomaly} | {empty} | {errors} | {rate(anomaly, normal, empty)} | "
            f"{md_cell(', '.join(models))} |"
        )
    if not grouped:
        lines.append("| | | | | | 0 | 0 | 0 | 0 | 0 | n/a | |")
    lines.append("")
    unlabeled = 0
    for record in grid:
        if record.get("error"):
            continue
        if sample_label(record, classify) is None and record.get("exp") in {"A", "B", "D", "C"}:
            extra = record.get("extra") or {}
            if record.get("exp") == "C" and extra.get("sub") == "c2":
                continue
            if extra.get("logprobs_mode") == "chat_fallback":
                continue
            unlabeled += 1
    if classify is None:
        lines.append("classify.py was not importable. Cell labels are null; anomaly counts above are zero.")
    elif unlabeled:
        lines.append(
            f"{unlabeled} non-error grid records stayed unlabeled (no prefix continuation to score, "
            "or the classifier returned an unexpected label)."
        )
    lines.append("")

    lines.append("### Anomalous continuations")
    lines.append("")
    any_examples = False
    for key in sorted(examples, key=lambda item: tuple(str(part) for part in item)):
        if not examples[key]:
            continue
        any_examples = True
        exp, sub, prefix, temperature, thinking = key
        lines.append(
            f"#### {exp} {sub} prefix={md_repr(prefix) if isinstance(prefix, str) else '`null`'} "
            f"temperature={fmt_temp(temperature)} thinking={thinking}"
        )
        lines.append("")
        for example in examples[key][:5]:
            lines.append(f"- {md_repr(example)}")
        lines.append("")
    if not any_examples:
        lines.append("None.")
        lines.append("")

    lines.append("### Experiment C")
    lines.append("")
    c1 = [r for r in grid if r.get("exp") == "C" and (r.get("extra") or {}).get("sub") == "c1"]
    c2 = [r for r in grid if r.get("exp") == "C" and (r.get("extra") or {}).get("sub") == "c2"]
    follower_counts = {"normal": 0, "anomaly": 0, "empty": 0, "unlabeled": 0}
    follower_total = 0
    for record in c1:
        if record.get("error"):
            continue
        content = record.get("content") if isinstance(record.get("content"), str) else ""
        for follower in can_followers(content):
            follower_total += 1
            res = call_classify(classify, "can", follower)
            label = res.get("label") if res else None
            if label in {"normal", "anomaly", "empty"}:
                follower_counts[label] += 1
            else:
                follower_counts["unlabeled"] += 1
    lines.append("#### c1 can-followers")
    lines.append("")
    lines.append(
        f"Records={len(c1)}. Followers={follower_total}. "
        f"normal={follower_counts['normal']} anomaly={follower_counts['anomaly']} "
        f"empty={follower_counts['empty']} unlabeled={follower_counts['unlabeled']}."
    )
    lines.append("")
    lines.append("#### c2 exact lines")
    lines.append("")
    if not c2:
        lines.append("No c2 records.")
        lines.append("")
    else:
        lines.append("| thinking | records | lines | exact | exact_rate | errors |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        by_thinking: dict[object, list[dict]] = defaultdict(list)
        for record in c2:
            by_thinking[record.get("thinking")].append(record)
        shown_non = []
        for thinking in sorted(by_thinking, key=lambda item: str(item)):
            rows = by_thinking[thinking]
            lines_n = exact_n = errors = 0
            for record in rows:
                if record.get("error"):
                    errors += 1
                    continue
                content = record.get("content") if isinstance(record.get("content"), str) else ""
                parts = content.splitlines()
                lines_n += len(parts)
                exact_n += sum(1 for part in parts if part == C2_TARGET)
                for part in parts:
                    if part != C2_TARGET and part not in shown_non and len(shown_non) < 10:
                        shown_non.append(part)
            exact_rate = f"{exact_n / lines_n:.4f}" if lines_n else "n/a"
            lines.append(
                f"| {thinking} | {len(rows)} | {lines_n} | {exact_n} | {exact_rate} | {errors} |"
            )
        lines.append("")
        lines.append("Non-matching lines (up to 10):")
        lines.append("")
        if shown_non:
            for part in shown_non:
                lines.append(f"- {md_repr(part)}")
        else:
            lines.append("None.")
        lines.append("")

    lines.append("### Experiment D")
    lines.append("")
    drecords = [r for r in grid if r.get("exp") == "D"]
    if not drecords:
        lines.append("No D records.")
        lines.append("")
        return
    lines.append(
        "Each block is the top-20 distribution at the first generated position "
        "(`exp(logprob)`), highest probability first."
    )
    lines.append("")
    for record in sorted(
        drecords,
        key=lambda rec: (
            fmt_temp(rec.get("temperature")),
            str(rec.get("thinking")),
            rec.get("sample_idx") if isinstance(rec.get("sample_idx"), int) else 0,
            str(rec.get("request_ts") or ""),
        ),
    ):
        extra = record.get("extra") or {}
        lines.append(
            f"#### D temperature={fmt_temp(record.get('temperature'))} "
            f"thinking={record.get('thinking')} sample={record.get('sample_idx')} "
            f"mode={extra.get('logprobs_mode')} http={record.get('http_status')}"
        )
        lines.append("")
        if record.get("error"):
            lines.append(f"Error: {md_cell(redact(str(record.get('error')), None) or '')}")
            lines.append("")
        items = logprob_items(record)
        if not items:
            lines.append("No logprobs content stored.")
            lines.append("")
            continue
        render_distribution(lines, items[0], "First generated position:")
        if extra.get("logprobs_mode") == "chat_fallback":
            indexes = after_can_indexes(items)
            if not indexes:
                lines.append("No `can` token boundary inside the stored logprobs content.")
                lines.append("")
            else:
                index = indexes[0]
                render_distribution(
                    lines,
                    items[index],
                    f"First position after a `can` match (logprobs index {index}):",
                )


def build_report(results: Path) -> str:
    records, files, bad = load_records(results)
    classify = load_classify()
    lines = [
        "# Prefix continuation harness report",
        "",
        "Raw records were reclassified from stored `content` when `pov.classify` imported.",
        "",
        f"Results dir: `{results}`",
        "",
        f"JSONL files: {', '.join(files) if files else '(none)'}",
        "",
        f"Records: {len(records)}. Malformed lines skipped: {bad}.",
        "",
    ]
    grid_n = sum(1 for record in records if record.get("exp") in {"A", "B", "C", "D"})
    lines.append(
        f"A–D records in the cell tables: {grid_n}. "
        f"Other exp values ({len(records) - grid_n}) stay in the JSONL inventory "
        "and are not expanded below."
    )
    lines.append("")
    if classify is None:
        lines.append("`pov/classify.py` is not importable. Labels in this report are null.")
        lines.append("")
    by_provider: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        by_provider[str(record.get("provider") or "unknown")].append(record)
    if not by_provider:
        lines.append("No records.")
        lines.append("")
    for provider in sorted(by_provider):
        render_provider(lines, provider, by_provider[provider], classify)
        lines.append("")
    lines.append("## Extended experiments")
    lines.append("")
    lines.append("See [extended.md](extended.md).")
    lines.append("")
    lines.append("## Hypothesis verdict")
    lines.append("")
    lines.append("See [local_root_cause.md](local_root_cause.md): root cause, failed router-level repairs, and the "
                 "direction-ablation fix, from CPU forward passes of the 1214 and 1017 checkpoints. Full write-up in "
                 "Chinese, including mitigations for API and self-hosted users: [final_report_zh.md](final_report_zh.md).")
    lines.append("")
    lines.append("## Other artifacts")
    lines.append("")
    artifacts = other_artifacts(results)
    if artifacts:
        for name in artifacts:
            lines.append(f"- [{name}]({name})")
    else:
        lines.append("None.")
    lines.append("")
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Aggregate harness JSONL into results/report.md")
    parser.add_argument("--results", default="results", help="Directory containing raw_*.jsonl")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    results = Path(args.results)
    if not results.is_absolute():
        results = Path.cwd() / results
    results.mkdir(parents=True, exist_ok=True)
    text = build_report(results)
    out = results / "report.md"
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {out} bytes={out.stat().st_size}", flush=True)


if __name__ == "__main__":
    main()
