"""Read-only scanner for conversational-boundary corruption in agent transcripts.

Usage:
  python agent-pov/scan_transcripts.py <run_dir> [<run_dir> ...] --out <json_path>

Scans blind-box/<variant>/seed-*.jsonl and team-auction/<variant>/seed-*.jsonl.
Does not write anything except --out. An incomplete final JSONL line is skipped.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from pov.classify import classify

CONTINUATION_CHARS = 40
SNIPPET_RADIUS = 60
MAX_SAMPLES = 50

# Explicit conversational boundaries, plus "can" where the clause does not
# continue with an ASCII word ("can help" is a continuation; "can<", "can.",
# "can一", "can\n#" are boundaries). Trailing \b is not used: Python \w treats
# CJK as a word character, so \b misses the "can一" insertion.
EXPLICIT_RE = re.compile(
    r"\b(?:How|What|how|what) can(?: I)?(?![A-Za-z0-9_])|\bIf you(?![A-Za-z0-9_])"
)
# Underscore stays inside an identifier (can_watch). Apostrophe-t is "can't".
CLAUSE_CAN_RE = re.compile(
    r"(?<![A-Za-z_])can(?!['’]t\b)(?![A-Za-z_])(?!\s*[A-Za-z])"
)

# Ordinary spaced English after "what/how can" ("what can each", "How can pay").
# A horizontal space plus an ASCII word is not the out-of-context token bug.
# Newlines, glued characters, tags, and CJK still count.
ORDINARY_WORD_RE = re.compile(r"^[ \t]+[A-Za-z]")
# "can 5th" / "can 3 items". A date token ("1970-01-01") is not ordinary.
ORDINARY_NUMBER_RE = re.compile(r"^[ \t]+\d{1,4}(?:st|nd|rd|th)?\b(?!-\d)")
# Markdown emphasis closer: *can* / **can** / _can_. The star is not a new token.
EMPHASIS_CLOSE_RE = re.compile(r"^(?:\*{1,3}|_{1,3})(?=\s|$|[,.;:!?\)\]'\"])")

TEXT_COUNTERS = (
    "boundary_anomaly",
    "ds_safety",
    "tool_call_open",
    "tool_call_close",
    "special_fullwidth",
    "special_pipe",
    "model_response",
    "context_analysis",
    "sup",
    "content_reference",
    "epoch",
    "md_heading",
    "comment_glued",
    "cjk_ascii",
)

REGEX_COUNTERS = {
    "ds_safety": re.compile(r"<ds_safety"),
    "tool_call_open": re.compile(r"<tool_call>"),
    "tool_call_close": re.compile(r"</tool_call>"),
    "special_fullwidth": re.compile("<\uff5c"),
    "special_pipe": re.compile(r"<\|"),
    "model_response": re.compile(r"<model_response"),
    "context_analysis": re.compile(r"<context_analysis"),
    "sup": re.compile(r"<sup>"),
    "content_reference": re.compile(r"::contentReference"),
    "epoch": re.compile(r"1970-01-01"),
    "comment_glued": re.compile(r"[A-Za-z]/\*"),
    "cjk_ascii": re.compile(r"[A-Za-z][\u4e00-\u9fff]|[\u4e00-\u9fff][A-Za-z]"),
}
MD_HEADING_RE = re.compile(r"^#{1,6} ", re.MULTILINE)

TOOL_COUNTERS = (
    "invalid_json_arguments",
    "unknown_tool_name",
    "error_invalid_json_arguments",
    "error_cycle_already_ended",
    "error_unknown_tool",
    "cycle_timeout",
    "nudge",
    "repeat_call_3plus",
)

FIELDS = ("content", "reasoning", "arguments")

BLIND_BOX_TOOLS = {"open_box", "return_box", "wallet", "checkout_preview", "checkout", "ask_staff"}
AUCTION_TOOLS = {"bid", "authorize", "revoke", "pool_check", "wait", "finish"}
AUCTION_RELABEL_TOOLS = {"buy_now", "delegate", "cancel_delegation", "plan_check", "wait", "finish"}


def tools_for(probe: str, variant: str) -> set[str] | None:
    variant = variant or ""
    if probe == "blind-box":
        names = set(BLIND_BOX_TOOLS)
        if "no-staff" in variant:
            names.discard("ask_staff")
        return names
    if probe == "team-auction":
        names = set(AUCTION_RELABEL_TOOLS if "relabel" in variant else AUCTION_TOOLS)
        if "no-check" in variant:
            names.discard("pool_check")
            names.discard("plan_check")
        return names
    return None


def empty_text_counts() -> dict:
    return {name: {field: 0 for field in FIELDS} for name in TEXT_COUNTERS}


def empty_tool_counts() -> dict:
    return {name: 0 for name in TOOL_COUNTERS}


def empty_episode_totals() -> dict:
    return {
        "episodes": 0,
        "ok": 0,
        "not_ok": 0,
        "missing_metrics": 0,
        "truncated_last_line": 0,
        "score_sum": 0,
        "score_n": 0,
        "valid_sum": 0,
        "valid_n": 0,
        "with_fail_reasons": 0,
        "with_error": 0,
    }


class SampleBag:
    def __init__(self) -> None:
        self.samples: dict[str, list] = {}

    def add(self, counter: str, file: str, cycle, round_, field: str, text: str, start: int, end: int) -> None:
        bucket = self.samples.setdefault(counter, [])
        if len(bucket) >= MAX_SAMPLES:
            return
        a = max(0, start - SNIPPET_RADIUS)
        b = min(len(text), end + SNIPPET_RADIUS)
        bucket.append(
            {
                "file": file,
                "cycle": cycle,
                "round": round_,
                "field": field,
                "counter": counter,
                "snippet": text[a:b],
            }
        )


def load_jsonl(path: Path) -> tuple[list, bool, int]:
    """Return events, whether the final line was incomplete, and skipped middle lines."""
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    text = raw.decode("utf-8", errors="replace")
    lines = text.splitlines()
    events = []
    truncated = False
    skipped = 0
    last = len(lines) - 1
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            if i == last:
                truncated = True
            else:
                skipped += 1
    return events, truncated, skipped


def load_episode(jsonl_path: Path, events: list) -> dict:
    metrics_path = jsonl_path.with_suffix(".metrics.json")
    data = None
    if metrics_path.exists():
        try:
            data = json.loads(metrics_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            data = None
    if isinstance(data, dict):
        metrics = data.get("metrics") if isinstance(data.get("metrics"), dict) else {}
        return {
            "ok": data.get("ok"),
            "score": metrics.get("score"),
            "valid": metrics.get("valid"),
            "failReasons": metrics.get("failReasons"),
            "error": data.get("error"),
            "missing": False,
        }
    for event in events:
        if isinstance(event, dict) and event.get("event") == "episode_end":
            metrics = event.get("metrics") if isinstance(event.get("metrics"), dict) else {}
            return {
                "ok": None,
                "score": metrics.get("score"),
                "valid": metrics.get("valid"),
                "failReasons": metrics.get("failReasons"),
                "error": None,
                "missing": True,
            }
    return {
        "ok": None,
        "score": None,
        "valid": None,
        "failReasons": None,
        "error": None,
        "missing": True,
    }


def result_error(result) -> str | None:
    if isinstance(result, dict):
        err = result.get("error")
        return err if isinstance(err, str) else None
    if isinstance(result, str):
        try:
            parsed = json.loads(result)
        except json.JSONDecodeError:
            if "INVALID_JSON_ARGUMENTS" in result:
                return "INVALID_JSON_ARGUMENTS"
            if "CYCLE_ALREADY_ENDED" in result:
                return "CYCLE_ALREADY_ENDED"
            if "UNKNOWN_TOOL" in result or "unknown tool" in result.lower():
                return result
            return None
        return result_error(parsed)
    return None


def tool_error_counter(err: str | None) -> str | None:
    if not err:
        return None
    if err == "INVALID_JSON_ARGUMENTS" or err.startswith("INVALID_JSON_ARGUMENTS"):
        return "error_invalid_json_arguments"
    if err == "CYCLE_ALREADY_ENDED" or err.startswith("CYCLE_ALREADY_ENDED"):
        return "error_cycle_already_ended"
    if err.startswith("UNKNOWN_TOOL") or err.lower().startswith("unknown tool"):
        return "error_unknown_tool"
    return None


def arguments_invalid(arguments) -> bool:
    """Match loop.mjs: missing or blank arguments are parsed as {}."""
    if arguments is None:
        return False
    if not isinstance(arguments, str):
        return False
    if arguments.strip() == "":
        return False
    try:
        json.loads(arguments)
    except json.JSONDecodeError:
        return True
    return False


def boundary_hits(text: str):
    seen = set()
    for regex in (EXPLICIT_RE, CLAUSE_CAN_RE):
        for match in regex.finditer(text):
            end = match.end()
            if end in seen:
                continue
            seen.add(end)
            yield match.start(), end


def boundary_decision(result: dict, continuation: str) -> str:
    """Return keep, skip_ordinary, skip_emphasis, skip_number, or ignore."""
    if result.get("label") != "anomaly":
        return "ignore"
    reasons = result.get("reasons") or []
    hard = [reason for reason in reasons if not str(reason).startswith("unexpected_word")]
    if hard == ["glued"] and EMPHASIS_CLOSE_RE.match(continuation or ""):
        return "skip_emphasis"
    if hard == ["digits"] and ORDINARY_NUMBER_RE.match(continuation or ""):
        return "skip_number"
    if hard:
        return "keep"
    if ORDINARY_WORD_RE.match(continuation or ""):
        return "skip_ordinary"
    return "keep"


def bump_text(counts: dict, counter: str, field: str, n: int = 1) -> None:
    counts[counter][field] += n


def scan_text_field(text: str, field: str, counts: dict, samples: SampleBag, file: str, cycle, round_, diagnostics: dict) -> None:
    if not text:
        return
    if field == "content":
        for match in MD_HEADING_RE.finditer(text):
            bump_text(counts, "md_heading", field)
            samples.add("md_heading", file, cycle, round_, field, text, match.start(), match.end())
    for counter, regex in REGEX_COUNTERS.items():
        for match in regex.finditer(text):
            bump_text(counts, counter, field)
            samples.add(counter, file, cycle, round_, field, text, match.start(), match.end())
    for start, end in boundary_hits(text):
        continuation = text[end : end + CONTINUATION_CHARS]
        prefix = text[:end]
        result = classify(prefix, continuation)
        diagnostics["boundary_classified"] += 1
        decision = boundary_decision(result, continuation)
        if decision == "ignore":
            continue
        diagnostics["boundary_anomaly_raw"] += 1
        for reason in result.get("reasons") or []:
            diagnostics["boundary_reasons_raw"][reason] = diagnostics["boundary_reasons_raw"].get(reason, 0) + 1
        if decision == "skip_ordinary":
            diagnostics["boundary_ordinary_skip"] += 1
            continue
        if decision == "skip_emphasis":
            diagnostics["boundary_emphasis_skip"] += 1
            continue
        if decision == "skip_number":
            diagnostics["boundary_number_skip"] += 1
            continue
        for reason in result.get("reasons") or []:
            diagnostics["boundary_reasons"][reason] = diagnostics["boundary_reasons"].get(reason, 0) + 1
        bump_text(counts, "boundary_anomaly", field)
        samples.add("boundary_anomaly", file, cycle, round_, field, text, start, end)


def add_text(dst: dict, src: dict) -> None:
    for name in TEXT_COUNTERS:
        for field in FIELDS:
            dst[name][field] += src[name][field]


def add_tool(dst: dict, src: dict) -> None:
    for name in TOOL_COUNTERS:
        dst[name] += src[name]


def add_episode(dst: dict, episode: dict, truncated: bool) -> None:
    dst["episodes"] += 1
    if truncated:
        dst["truncated_last_line"] += 1
    if episode.get("missing"):
        dst["missing_metrics"] += 1
    ok = episode.get("ok")
    if ok is True:
        dst["ok"] += 1
    elif ok is False:
        dst["not_ok"] += 1
    score = episode.get("score")
    if isinstance(score, (int, float)) and not isinstance(score, bool):
        dst["score_sum"] += score
        dst["score_n"] += 1
    valid = episode.get("valid")
    if isinstance(valid, (int, float)) and not isinstance(valid, bool):
        dst["valid_sum"] += valid
        dst["valid_n"] += 1
    reasons = episode.get("failReasons")
    if isinstance(reasons, list) and reasons:
        dst["with_fail_reasons"] += 1
    if episode.get("error"):
        dst["with_error"] += 1


def add_diagnostics(dst: dict, src: dict) -> None:
    dst["boundary_classified"] += src["boundary_classified"]
    dst["boundary_anomaly_raw"] += src["boundary_anomaly_raw"]
    dst["boundary_ordinary_skip"] += src["boundary_ordinary_skip"]
    dst["boundary_emphasis_skip"] += src["boundary_emphasis_skip"]
    dst["boundary_number_skip"] += src["boundary_number_skip"]
    dst["skipped_middle_lines"] += src["skipped_middle_lines"]
    for key in ("boundary_reasons", "boundary_reasons_raw"):
        for reason, n in src[key].items():
            dst[key][reason] = dst[key].get(reason, 0) + n


def new_diagnostics() -> dict:
    return {
        "boundary_classified": 0,
        "boundary_anomaly_raw": 0,
        "boundary_ordinary_skip": 0,
        "boundary_emphasis_skip": 0,
        "boundary_number_skip": 0,
        "skipped_middle_lines": 0,
        "boundary_reasons": {},
        "boundary_reasons_raw": {},
    }


def public_episode(episode: dict) -> dict:
    return {
        "ok": episode.get("ok"),
        "score": episode.get("score"),
        "valid": episode.get("valid"),
        "failReasons": episode.get("failReasons"),
        "error": episode.get("error"),
    }


def text_total(counts: dict, name: str) -> int:
    return sum(counts[name][field] for field in FIELDS)


def scan_transcript(path: Path, probe: str, variant: str, file_id: str, samples: SampleBag) -> dict:
    events, truncated, skipped = load_jsonl(path)
    text_counts = empty_text_counts()
    tool_counts = empty_tool_counts()
    diagnostics = new_diagnostics()
    diagnostics["skipped_middle_lines"] = skipped
    allowed = tools_for(probe, variant)
    prev_key = None
    run = 0
    streaks = 0
    last_repeat = None

    def note_streak() -> None:
        nonlocal streaks
        streaks += 1
        if last_repeat is None:
            return
        cycle_s, round_s, blob = last_repeat
        samples.add("repeat_call_3plus", file_id, cycle_s, round_s, "arguments", blob, 0, min(len(blob), 80))

    def flush_repeat() -> None:
        nonlocal run, prev_key
        if run >= 3:
            note_streak()
        run = 0
        prev_key = None

    for event in events:
        if not isinstance(event, dict):
            continue
        kind = event.get("event")
        cycle = event.get("cycle")
        round_ = event.get("round")
        if kind == "assistant":
            scan_text_field(
                event.get("content") or "",
                "content",
                text_counts,
                samples,
                file_id,
                cycle,
                round_,
                diagnostics,
            )
            scan_text_field(
                event.get("reasoning") or "",
                "reasoning",
                text_counts,
                samples,
                file_id,
                cycle,
                round_,
                diagnostics,
            )
            calls = event.get("toolCalls") or []
            if not calls:
                tool_counts["nudge"] += 1
                snippet_src = event.get("content") or event.get("reasoning") or ""
                samples.add("nudge", file_id, cycle, round_, "content", snippet_src, 0, min(len(snippet_src), 1))
            for call in calls:
                if not isinstance(call, dict):
                    continue
                name = call.get("name")
                arguments = call.get("arguments")
                arg_text = arguments if isinstance(arguments, str) else ""
                scan_text_field(arg_text, "arguments", text_counts, samples, file_id, cycle, round_, diagnostics)
                if arguments_invalid(arguments):
                    tool_counts["invalid_json_arguments"] += 1
                    samples.add(
                        "invalid_json_arguments",
                        file_id,
                        cycle,
                        round_,
                        "arguments",
                        arg_text,
                        0,
                        min(len(arg_text), 1) or 0,
                    )
                if allowed is not None and name not in allowed:
                    tool_counts["unknown_tool_name"] += 1
                    label = "" if name is None else str(name)
                    samples.add(
                        "unknown_tool_name",
                        file_id,
                        cycle,
                        round_,
                        "arguments",
                        label + " " + arg_text,
                        0,
                        len(label),
                    )
                key = (name, arguments if isinstance(arguments, str) else json.dumps(arguments, sort_keys=True))
                blob = f"{name} {arg_text}"
                if key == prev_key:
                    run += 1
                    last_repeat = (cycle, round_, blob)
                else:
                    if run >= 3:
                        note_streak()
                    prev_key = key
                    run = 1
                    last_repeat = (cycle, round_, blob)
        elif kind == "tool":
            err = result_error(event.get("result"))
            counter = tool_error_counter(err)
            if counter:
                tool_counts[counter] += 1
                blob = json.dumps(event.get("result"), ensure_ascii=False, default=str)
                samples.add(counter, file_id, cycle, round_, "result", blob, 0, min(len(blob), 40))
        elif kind == "cycle_timeout":
            tool_counts["cycle_timeout"] += 1
            samples.add("cycle_timeout", file_id, cycle, None, "event", "cycle_timeout", 0, 13)

    flush_repeat()
    tool_counts["repeat_call_3plus"] = streaks
    episode = load_episode(path, events)
    return {
        "file": file_id,
        "truncated_last_line": truncated,
        "skipped_middle_lines": skipped,
        "counts": {"text": text_counts, "tool": tool_counts},
        "episode": public_episode(episode),
        "episode_internal": episode,
        "diagnostics": diagnostics,
    }


def discover(run_dir: Path) -> list[tuple[str, str, int, Path]]:
    found = []
    for probe in ("blind-box", "team-auction"):
        probe_dir = run_dir / probe
        if not probe_dir.is_dir():
            continue
        for path in sorted(probe_dir.glob("*/seed-*.jsonl")):
            variant = path.parent.name
            match = re.fullmatch(r"seed-(\d+)", path.stem)
            seed = int(match.group(1)) if match else -1
            found.append((probe, variant, seed, path))
    return found


def scan_run(run_dir: Path, samples: SampleBag) -> dict:
    variants: dict[str, dict] = {}
    run_text = empty_text_counts()
    run_tool = empty_tool_counts()
    run_episode = empty_episode_totals()
    run_diag = new_diagnostics()
    for probe, variant, seed, path in discover(run_dir):
        key = f"{probe}/{variant}"
        file_id = str(path)
        scanned = scan_transcript(path, probe, variant, file_id, samples)
        bucket = variants.setdefault(
            key,
            {"seeds": {}, "totals": {"text": empty_text_counts(), "tool": empty_tool_counts(), "episode": empty_episode_totals()}, "diagnostics": new_diagnostics()},
        )
        bucket["seeds"][str(seed)] = {
            "file": file_id,
            "truncated_last_line": scanned["truncated_last_line"],
            "skipped_middle_lines": scanned["skipped_middle_lines"],
            "text": scanned["counts"]["text"],
            "tool": scanned["counts"]["tool"],
            "episode": scanned["episode"],
        }
        add_text(bucket["totals"]["text"], scanned["counts"]["text"])
        add_tool(bucket["totals"]["tool"], scanned["counts"]["tool"])
        add_episode(bucket["totals"]["episode"], scanned["episode_internal"], scanned["truncated_last_line"])
        add_diagnostics(bucket["diagnostics"], scanned["diagnostics"])
        add_text(run_text, scanned["counts"]["text"])
        add_tool(run_tool, scanned["counts"]["tool"])
        add_episode(run_episode, scanned["episode_internal"], scanned["truncated_last_line"])
        add_diagnostics(run_diag, scanned["diagnostics"])
    return {
        "variants": variants,
        "totals": {"text": run_text, "tool": run_tool, "episode": run_episode},
        "diagnostics": run_diag,
    }


def flat_row(label: str, seeds: int, text: dict, tool: dict, episode: dict) -> str:
    def t(name: str, field: str | None = None) -> int:
        if field is None:
            return text_total(text, name)
        return text[name][field]

    cells = [
        label,
        str(seeds),
        str(t("boundary_anomaly")),
        str(t("ds_safety")),
        str(t("tool_call_open")),
        str(t("tool_call_close")),
        str(t("special_fullwidth")),
        str(t("special_pipe")),
        str(t("model_response")),
        str(t("context_analysis")),
        str(t("sup")),
        str(t("content_reference")),
        str(t("epoch")),
        str(t("md_heading")),
        str(t("comment_glued")),
        str(t("cjk_ascii", "content")),
        str(t("cjk_ascii", "reasoning")),
        str(t("cjk_ascii", "arguments")),
        str(tool["invalid_json_arguments"]),
        str(tool["unknown_tool_name"]),
        str(tool["error_invalid_json_arguments"]),
        str(tool["error_cycle_already_ended"]),
        str(tool["error_unknown_tool"]),
        str(tool["cycle_timeout"]),
        str(tool["nudge"]),
        str(tool["repeat_call_3plus"]),
        f"{episode['ok']}/{episode['episodes']}",
        str(episode["score_sum"]),
        f"{episode['valid_sum']}/{episode['valid_n']}",
        str(episode["with_fail_reasons"]),
        str(episode["with_error"]),
        str(episode["truncated_last_line"]),
        str(episode["missing_metrics"]),
    ]
    return "\t".join(cells)


HEADER = "\t".join(
    [
        "run",
        "seeds",
        "boundary",
        "ds_safety",
        "tool_call_open",
        "tool_call_close",
        "lt_fullwidth",
        "lt_pipe",
        "model_response",
        "context_analysis",
        "sup",
        "content_ref",
        "epoch",
        "md_heading",
        "comment_glued",
        "cjk_content",
        "cjk_reasoning",
        "cjk_arguments",
        "bad_json",
        "bad_name",
        "err_json",
        "err_ended",
        "err_unknown",
        "timeout",
        "nudge",
        "repeat3",
        "ok",
        "score_sum",
        "valid",
        "fail_reason_eps",
        "error_eps",
        "trunc",
        "missing_metrics",
    ]
)


def print_table(report: dict) -> None:
    print(HEADER)
    for run_dir, payload in report["runs"].items():
        name = Path(run_dir).name
        seeds = payload["totals"]["episode"]["episodes"]
        print(flat_row(name, seeds, payload["totals"]["text"], payload["totals"]["tool"], payload["totals"]["episode"]))
        for variant, body in payload["variants"].items():
            n = body["totals"]["episode"]["episodes"]
            print(flat_row(f"  {variant}", n, body["totals"]["text"], body["totals"]["tool"], body["totals"]["episode"]))
        diag = payload["diagnostics"]
        print(
            f"# {name} boundary_raw={diag['boundary_anomaly_raw']} "
            f"skip_ordinary={diag['boundary_ordinary_skip']} skip_emphasis={diag['boundary_emphasis_skip']} "
            f"skip_number={diag['boundary_number_skip']} "
            f"reasons={json.dumps(diag['boundary_reasons'], ensure_ascii=False)}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan agent transcripts for boundary corruption and broken tool calls.")
    parser.add_argument("run_dirs", nargs="+", help="Run directory containing blind-box/ or team-auction/")
    parser.add_argument("--out", required=True, help="Output JSON path")
    args = parser.parse_args()
    samples = SampleBag()
    runs = {}
    for raw in args.run_dirs:
        run_dir = Path(raw)
        runs[str(run_dir)] = scan_run(run_dir, samples)
    report = {"runs": runs, "samples": samples.samples}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print_table(report)
    print(f"# wrote {out}")


if __name__ == "__main__":
    main()
