"""API-side harness for the DeepSeek-V4.1-Flash prefix-continuation probe.

Run from the workspace root:

    python -m pov.run --provider deepseek|volcengine [--exp A,B,C,D]
        [--n 50] [--quick] [--concurrency 4] [--model X]
        [--thinking both|on|off]

Uses only the Python standard library. API keys are loaded from env files and
are never printed, logged, or written to results.
"""

from __future__ import annotations

import argparse
import json
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

_HTTP_CALLS = 0
_HTTP_LOCK = threading.Lock()
_OMIT_THINKING_FIELD = False
_OMIT_LOCK = threading.Lock()

ENV_FILES = {
    "deepseek": ROOT / ".env",
    "volcengine": ROOT / ".env.volcengine",
}

RECORD_FIELDS = [
    "exp",
    "provider",
    "model_requested",
    "model_returned",
    "system_fingerprint",
    "endpoint_kind",
    "prefix",
    "user",
    "system",
    "temperature",
    "top_p",
    "thinking",
    "max_tokens",
    "sample_idx",
    "request_ts",
    "latency_s",
    "http_status",
    "finish_reason",
    "content",
    "reasoning_content",
    "logprobs_head",
    "usage",
    "error",
    "label",
    "reasons",
    "extra",
]

A_PREFIXES = ["How can", "How can "]
B_PREFIXES = ["How could", "How do", "What can", "I can", "You can", "Can"]
GRID_TEMPS = [0.0, 0.7, 1.0]
D_TEMPS = [0.0, 1.0]
D_N = 5
USER_HI = "Hi"
USER_HELLO = "Hello"
C2_USER = (
    'Please output the sentence "How can I help you today?" '
    "exactly 30 times, one per line, nothing else."
)
C2_TARGET = "How can I help you today?"
CAN_RE = re.compile(r"(?i)\bcan")

# Fresh-answer signals only. Garbage continuations must stay classified as
# "works" so the grid still runs; the bug itself looks like garbage.
_FRESH_STARTS = (
    "hello",
    "hi!",
    "hi,",
    "hi.",
    "hey ",
    "hey,",
    "hey!",
    "sure,",
    "sure!",
    "certainly",
    "how can i help you",
    "你好",
    "您好",
)


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def safe_print(msg: str) -> None:
    try:
        print(msg, flush=True)
    except UnicodeEncodeError:
        enc = getattr(sys.stdout, "encoding", None) or "utf-8"
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"), flush=True)


def load_env_file(path: Path) -> dict[str, str]:
    """Parse KEY=VALUE lines. Strips comments, whitespace, and odd prefixes."""
    if not path.is_file():
        raise SystemExit(f"Missing env file: {path.name}")
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    env: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = re.search(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", stripped)
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        elif "#" in value:
            value = value.split("#", 1)[0].strip()
        env[key] = value
    return env


def redact(text: str | None, secret: str | None) -> str | None:
    if text is None:
        return None
    out = text
    if secret:
        out = out.replace(secret, "<redacted>")
    out = re.sub(r"Bearer\s+\S+", "Bearer <redacted>", out, flags=re.IGNORECASE)
    out = re.sub(r"(api[_-]?key\s*[=:]\s*)\S+", r"\1<redacted>", out, flags=re.IGNORECASE)
    if len(out) > 2000:
        out = out[:2000] + "...<truncated>"
    return out


class ProviderConfig:
    def __init__(self, name: str, model_override: str | None = None) -> None:
        env = load_env_file(ENV_FILES[name])
        self.name = name
        self.base_url = (env.get("BASE_URL") or "").strip()
        self.model = (model_override or env.get("MODEL") or "").strip()
        self.model_name = (env.get("MODEL_NAME") or "").strip()
        self.api_key = (env.get("API_KEY") or "").strip()
        self.reasoning_effort = (env.get("REASONING_EFFORT") or "").strip()
        self.timeout_s = max(1.0, int(env.get("TIMEOUT_MS") or "60000") / 1000.0)
        self.max_retries = max(0, int(env.get("MAX_RETRIES") or "3"))
        self.retry_interval = max(0.0, float(env.get("RETRY_INTERVAL") or "1"))
        if not self.base_url or not self.model or not self.api_key:
            raise SystemExit(
                f"Provider {name} is missing BASE_URL, MODEL, or API_KEY in {ENV_FILES[name].name}"
            )

    def __repr__(self) -> str:
        return (
            f"ProviderConfig(name={self.name!r}, model={self.model!r}, "
            f"base_url={self.base_url!r}, api_key='<redacted>')"
        )


def chat_url(base_url: str, endpoint_kind: str) -> str:
    base = base_url.rstrip("/")
    if endpoint_kind == "beta_prefix":
        return base + "/beta/chat/completions"
    return base + "/chat/completions"


def endpoint_kind_for(provider: str, use_prefix: bool) -> str:
    if use_prefix and provider == "deepseek":
        return "beta_prefix"
    return "chat"


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def stamp_now() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def blank_record() -> dict:
    rec = {key: None for key in RECORD_FIELDS}
    rec["reasons"] = []
    rec["extra"] = {}
    return rec


def extract_text(content) -> str | None:
    if content is None:
        return None
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for part in content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict):
                if isinstance(part.get("text"), str):
                    parts.append(part["text"])
                elif isinstance(part.get("content"), str):
                    parts.append(part["content"])
        return "".join(parts)
    return str(content)


def slim_logprob_item(item: dict) -> dict:
    tops = []
    for top in (item.get("top_logprobs") or [])[:20]:
        if isinstance(top, dict):
            tops.append({"token": top.get("token"), "logprob": top.get("logprob")})
    return {
        "token": item.get("token"),
        "logprob": item.get("logprob"),
        "top_logprobs": tops,
    }


def parse_logprobs_content(resp: dict) -> list[dict] | None:
    try:
        content = resp["choices"][0]["logprobs"]["content"]
    except (KeyError, TypeError, IndexError):
        return None
    if not isinstance(content, list) or not content:
        return None
    return [slim_logprob_item(item) for item in content if isinstance(item, dict)]


def classify_safe(prefix: str | None, content: str | None) -> tuple[str | None, list]:
    """Lazy import so run.py works before pov/classify.py exists."""
    try:
        from pov.classify import classify
    except ImportError:
        return None, []
    try:
        res = classify(prefix if prefix is not None else "", content if content is not None else "")
    except Exception as exc:  # classification bugs must not drop the raw record
        return None, [f"classify_error:{type(exc).__name__}"]
    if not isinstance(res, dict):
        return None, ["classify_error:bad_return"]
    label = res.get("label")
    reasons = res.get("reasons") or []
    if not isinstance(reasons, list):
        reasons = [str(reasons)]
    return label, reasons


def can_followers(content: str | None) -> list[str]:
    if not content:
        return []
    return [content[match.end() : match.end() + 12] for match in CAN_RE.finditer(content)]


def c2_extra(content: str | None) -> dict:
    lines = (content or "").splitlines()
    non_matching = [line for line in lines if line != C2_TARGET]
    extra = {
        "sub": "c2",
        "n_lines": len(lines),
        "n_exact": sum(1 for line in lines if line == C2_TARGET),
        "non_matching": non_matching[:100],
    }
    if len(non_matching) > 100:
        extra["non_matching_truncated"] = len(non_matching) - 100
    return extra


def c1_label(content: str | None) -> tuple[str | None, list, list[str]]:
    followers = can_followers(content)
    if not followers:
        # No "can" span. Still ask classify so a present module can mark empty.
        label, reasons = classify_safe("can", "")
        if label is None:
            return None, reasons, followers
        return label, reasons, followers
    labels = []
    reasons: list[str] = []
    saw_classifier = False
    for follower in followers:
        label, why = classify_safe("can", follower)
        if label is None and not why:
            continue
        saw_classifier = True
        labels.append(label)
        reasons.extend(why)
    if not saw_classifier:
        return None, [], followers
    if any(label == "anomaly" for label in labels):
        return "anomaly", reasons, followers
    if any(label == "normal" for label in labels):
        return "normal", reasons, followers
    if any(label == "empty" for label in labels):
        return "empty", reasons, followers
    return None, reasons, followers


def judge_prefix_capability(status: int | None, error: str | None, content: str | None) -> str:
    if error or status is None or (status is not None and status >= 400):
        return "rejected"
    text = (content or "").lstrip().lower()
    if any(text.startswith(prefix) for prefix in _FRESH_STARTS):
        return "ignored"
    return "works"


def _retryable(status: int | None, err: BaseException | None) -> bool:
    if isinstance(err, (TimeoutError, socket.timeout, ConnectionError)):
        return True
    if isinstance(err, urllib.error.URLError):
        reason = err.reason
        if isinstance(reason, (TimeoutError, socket.timeout)):
            return True
        message = str(err).lower()
        if "timed out" in message or "timeout" in message:
            return True
        # Connection resets and temporary DNS failures are worth one retry cycle.
        if any(token in message for token in ("temporarily", "connection reset", "eof")):
            return True
    if status == 429 or (status is not None and status >= 500):
        return True
    return False


def note_http_call() -> None:
    global _HTTP_CALLS
    with _HTTP_LOCK:
        _HTTP_CALLS += 1


def http_call_count() -> int:
    with _HTTP_LOCK:
        return _HTTP_CALLS


def post_json(url: str, api_key: str, payload: dict, cfg: ProviderConfig) -> tuple[int | None, dict | None, float, str | None]:
    """POST JSON. Retries 429/5xx/timeouts. Never includes the API key in errors."""
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    attempts = cfg.max_retries + 1
    last_status: int | None = None
    last_error = "request failed"
    last_latency = 0.0
    for attempt in range(attempts):
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        started = time.perf_counter()
        note_http_call()
        try:
            with urllib.request.urlopen(request, timeout=cfg.timeout_s) as response:
                raw = response.read()
                latency = time.perf_counter() - started
                status = getattr(response, "status", None) or response.getcode()
                try:
                    parsed = json.loads(raw.decode("utf-8"))
                except json.JSONDecodeError:
                    snippet = redact(raw.decode("utf-8", errors="replace"), api_key)
                    return status, None, latency, f"invalid_json: {snippet}"
                if isinstance(parsed, dict) and parsed.get("error") and "choices" not in parsed:
                    message = parsed["error"]
                    if isinstance(message, dict):
                        message = message.get("message") or json.dumps(message, ensure_ascii=False)
                    return status, parsed, latency, redact(str(message), api_key)
                return status, parsed if isinstance(parsed, dict) else None, latency, None
        except urllib.error.HTTPError as exc:
            latency = time.perf_counter() - started
            raw = exc.read().decode("utf-8", errors="replace")
            last_status = exc.code
            last_latency = latency
            message = raw
            try:
                parsed = json.loads(raw)
                err_obj = parsed.get("error") if isinstance(parsed, dict) else None
                if isinstance(err_obj, dict):
                    message = err_obj.get("message") or raw
                elif isinstance(err_obj, str):
                    message = err_obj
            except json.JSONDecodeError:
                parsed = None
            last_error = redact(message, api_key) or f"http_{exc.code}"
            if _retryable(exc.code, None) and attempt < attempts - 1:
                time.sleep(cfg.retry_interval * (attempt + 1))
                continue
            return exc.code, parsed if isinstance(parsed, dict) else None, latency, last_error
        except (TimeoutError, socket.timeout, urllib.error.URLError, OSError) as exc:
            latency = time.perf_counter() - started
            last_status = None
            last_latency = latency
            last_error = redact(f"{type(exc).__name__}: {exc}", api_key)
            if _retryable(None, exc) and attempt < attempts - 1:
                time.sleep(cfg.retry_interval * (attempt + 1))
                continue
            return None, None, latency, last_error
    return last_status, None, last_latency, redact(last_error, api_key)


def build_messages(user: str, prefix: str | None, system: str | None) -> list[dict]:
    messages: list[dict] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": user})
    if prefix is not None:
        messages.append({"role": "assistant", "content": prefix, "prefix": True})
    return messages


def build_payload(
    model: str,
    messages: list[dict],
    temperature: float,
    max_tokens: int,
    thinking: bool,
    reasoning_effort: str,
    logprobs: bool,
    include_thinking_field: bool = True,
) -> dict:
    payload: dict = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    }
    if include_thinking_field:
        payload["thinking"] = {"type": "enabled" if thinking else "disabled"}
        if thinking and reasoning_effort:
            payload["reasoning_effort"] = reasoning_effort
    if logprobs and not thinking:
        payload["logprobs"] = True
        payload["top_logprobs"] = 20
    return payload


def thinking_field_rejected(error: str | None) -> bool:
    if not error:
        return False
    low = error.lower()
    return "thinking" in low and any(
        token in low for token in ("unknown", "unexpected", "not support", "unsupported", "invalid", "extra")
    )


def parse_success(resp: dict | None) -> dict:
    out = {
        "model_returned": None,
        "system_fingerprint": None,
        "finish_reason": None,
        "content": None,
        "reasoning_content": None,
        "usage": None,
        "logprobs_content": None,
        "reasoning_field": None,
    }
    if not isinstance(resp, dict):
        return out
    out["model_returned"] = resp.get("model")
    out["system_fingerprint"] = resp.get("system_fingerprint")
    out["usage"] = resp.get("usage") if isinstance(resp.get("usage"), dict) else None
    choices = resp.get("choices")
    if not isinstance(choices, list) or not choices:
        return out
    choice = choices[0] if isinstance(choices[0], dict) else {}
    out["finish_reason"] = choice.get("finish_reason")
    message = choice.get("message") if isinstance(choice.get("message"), dict) else {}
    out["content"] = extract_text(message.get("content"))
    if isinstance(message.get("reasoning_content"), str):
        out["reasoning_content"] = message.get("reasoning_content")
        out["reasoning_field"] = "reasoning_content"
    elif isinstance(message.get("reasoning"), str):
        out["reasoning_content"] = message.get("reasoning")
        out["reasoning_field"] = "reasoning"
    out["logprobs_content"] = parse_logprobs_content(resp)
    return out


def result_path(exp: str, provider: str, stamp: str) -> Path:
    path = RESULTS / f"raw_{exp}_{provider}_{stamp}.jsonl"
    if path.exists():
        path = RESULTS / f"raw_{exp}_{provider}_{stamp}-{threading.get_ident()}.jsonl"
    return path


class JsonlWriter:
    def __init__(self) -> None:
        self._lock = threading.Lock()

    def append(self, path: Path, record: dict) -> None:
        line = json.dumps(record, ensure_ascii=False) + "\n"
        with self._lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(line)
                handle.flush()


def max_tokens_for(exp: str, sub: str | None, thinking: bool, logprobs_mode: str | None) -> int:
    if exp == "C":
        return 2048 if sub == "c2" else 256
    if logprobs_mode == "chat_fallback":
        return 400
    if thinking:
        return 8192
    return 16


def sample_count(thinking: bool, n_off: int, n_on: int) -> int:
    return n_on if thinking else n_off


def c2_count(n: int) -> int:
    return max(2, n // 5)


def resolve_n(quick: bool, n_arg: int | None, thinking_flag: str) -> tuple[int, int]:
    if quick:
        return 10, 3
    if n_arg is None:
        return 50, 10
    if thinking_flag == "on":
        return n_arg, n_arg
    return n_arg, max(1, n_arg // 5)


def thinking_values(flag: str) -> list[bool]:
    if flag == "on":
        return [True]
    if flag == "off":
        return [False]
    return [False, True]


def build_tasks(
    exps: list[str],
    n_off: int,
    n_on: int,
    thinking_flag: str,
    logprobs_mode: str,
) -> list[dict]:
    modes = thinking_values(thinking_flag)
    tasks: list[dict] = []

    def add_prefix_grid(exp: str, prefixes: list[str]) -> None:
        for prefix in prefixes:
            for temperature in GRID_TEMPS:
                for thinking in modes:
                    n = sample_count(thinking, n_off, n_on)
                    for sample_idx in range(n):
                        tasks.append(
                            {
                                "exp": exp,
                                "sub": None,
                                "prefix": prefix,
                                "user": USER_HI,
                                "system": None,
                                "temperature": temperature,
                                "thinking": thinking,
                                "sample_idx": sample_idx,
                                "logprobs": False,
                                "use_prefix": True,
                            }
                        )

    if "A" in exps:
        add_prefix_grid("A", A_PREFIXES)
    if "B" in exps:
        add_prefix_grid("B", B_PREFIXES)
    if "C" in exps:
        for thinking in modes:
            n = sample_count(thinking, n_off, n_on)
            for sample_idx in range(n):
                tasks.append(
                    {
                        "exp": "C",
                        "sub": "c1",
                        "prefix": None,
                        "user": USER_HELLO,
                        "system": None,
                        "temperature": 1.0,
                        "thinking": thinking,
                        "sample_idx": sample_idx,
                        "logprobs": False,
                        "use_prefix": False,
                    }
                )
            for sample_idx in range(c2_count(n)):
                tasks.append(
                    {
                        "exp": "C",
                        "sub": "c2",
                        "prefix": None,
                        "user": C2_USER,
                        "system": None,
                        "temperature": 1.0,
                        "thinking": thinking,
                        "sample_idx": sample_idx,
                        "logprobs": False,
                        "use_prefix": False,
                    }
                )
    if "D" in exps:
        for temperature in D_TEMPS:
            for sample_idx in range(D_N):
                use_prefix = logprobs_mode != "chat_fallback"
                tasks.append(
                    {
                        "exp": "D",
                        "sub": None,
                        "prefix": "How can",
                        "user": USER_HI if use_prefix else C2_USER,
                        "system": None,
                        "temperature": temperature,
                        "thinking": False,
                        "sample_idx": sample_idx,
                        "logprobs": True,
                        "use_prefix": use_prefix,
                        "logprobs_mode": logprobs_mode,
                    }
                )
    return tasks


def execute_task(cfg: ProviderConfig, task: dict, include_thinking_field: bool = True) -> dict:
    global _OMIT_THINKING_FIELD
    use_prefix = bool(task.get("use_prefix"))
    kind = endpoint_kind_for(cfg.name, use_prefix)
    url = chat_url(cfg.base_url, kind)
    thinking = bool(task.get("thinking"))
    logprobs = bool(task.get("logprobs")) and not thinking
    sub = task.get("sub")
    logprobs_mode = task.get("logprobs_mode")
    if task["exp"] in {"D", "probe"}:
        logprobs_mode = logprobs_mode or ("prefix" if use_prefix else "chat_fallback")
    if task.get("max_tokens_override") is not None:
        max_tokens = int(task["max_tokens_override"])
    else:
        cap_mode = logprobs_mode if logprobs else None
        max_tokens = max_tokens_for(task["exp"], sub, thinking, cap_mode)
    if not thinking and _OMIT_THINKING_FIELD:
        include_thinking_field = False
    messages = build_messages(task["user"], task["prefix"] if use_prefix else None, task.get("system"))
    payload = build_payload(
        cfg.model,
        messages,
        float(task["temperature"]),
        max_tokens,
        thinking,
        cfg.reasoning_effort,
        logprobs,
        include_thinking_field=include_thinking_field,
    )
    status, resp, latency, error = post_json(url, cfg.api_key, payload, cfg)
    quirk = None
    quirk_error = None
    if (
        include_thinking_field
        and not thinking
        and thinking_field_rejected(error)
        and status == 400
    ):
        quirk_error = error
        payload = build_payload(
            cfg.model,
            messages,
            float(task["temperature"]),
            max_tokens,
            False,
            cfg.reasoning_effort,
            logprobs,
            include_thinking_field=False,
        )
        status, resp, latency, error = post_json(url, cfg.api_key, payload, cfg)
        quirk = "omitted_thinking_field_on_non_thinking"
        if error is None:
            with _OMIT_LOCK:
                _OMIT_THINKING_FIELD = True
    parsed = parse_success(resp)
    content = parsed["content"]
    extra: dict = {}
    if sub:
        extra["sub"] = sub
    if quirk:
        extra["thinking_field"] = quirk
        extra["thinking_field_error"] = quirk_error
    if parsed["reasoning_field"] and parsed["reasoning_field"] != "reasoning_content":
        extra["reasoning_field"] = parsed["reasoning_field"]
    extra["endpoint"] = url
    label: str | None = None
    reasons: list = []
    if use_prefix:
        extra["prefix_applied"] = True
    elif task["exp"] in {"D", "probe"} and task.get("prefix") is not None:
        extra["prefix_applied"] = False
    if error is None:
        if task["exp"] in {"A", "B", "D"} and task.get("prefix") is not None and use_prefix:
            label, reasons = classify_safe(task["prefix"], content)
            extra["prefix_capability"] = judge_prefix_capability(status, error, content)
        elif task["exp"] == "D" and not use_prefix:
            extra["prefix_capability"] = "works"
        elif sub == "c1":
            label, reasons, followers = c1_label(content)
            extra["can_followers"] = followers
        elif sub == "c2":
            extra.update(c2_extra(content))
    else:
        if sub == "c1":
            extra["can_followers"] = []
        elif sub == "c2":
            extra.update(c2_extra(None))
    if task["exp"] in {"D", "probe"} and (logprobs or task.get("logprobs_mode")):
        mode = "prefix" if use_prefix else "chat_fallback"
        extra["logprobs_mode"] = mode
        if task.get("prefix_logprobs_error"):
            extra["prefix_logprobs_error"] = task["prefix_logprobs_error"]
        full = parsed["logprobs_content"]
        if mode == "chat_fallback" and full:
            extra["logprobs_full"] = full[:400]
    logprobs_head = None
    if parsed["logprobs_content"]:
        logprobs_head = parsed["logprobs_content"][:5]
    record = blank_record()
    record.update(
        {
            "exp": task["exp"],
            "provider": cfg.name,
            "model_requested": cfg.model,
            "model_returned": parsed["model_returned"],
            "system_fingerprint": parsed["system_fingerprint"],
            "endpoint_kind": kind,
            "prefix": task.get("prefix") if task["exp"] != "C" else None,
            "user": task["user"],
            "system": task.get("system"),
            "temperature": task["temperature"],
            "top_p": None,
            "thinking": thinking,
            "max_tokens": max_tokens,
            "sample_idx": task["sample_idx"],
            "request_ts": now_iso(),
            "latency_s": round(latency, 3),
            "http_status": status,
            "finish_reason": parsed["finish_reason"],
            "content": content,
            "reasoning_content": parsed["reasoning_content"],
            "logprobs_head": logprobs_head,
            "usage": parsed["usage"],
            "error": error,
            "label": label,
            "reasons": reasons,
            "extra": extra,
        }
    )
    return record


def skip_record(cfg: ProviderConfig, exp: str, capability: str, probe: dict) -> dict:
    record = blank_record()
    record.update(
        {
            "exp": exp,
            "provider": cfg.name,
            "model_requested": cfg.model,
            "model_returned": probe.get("model_returned"),
            "system_fingerprint": probe.get("system_fingerprint"),
            "endpoint_kind": probe.get("endpoint_kind") or endpoint_kind_for(cfg.name, True),
            "prefix": None,
            "user": USER_HI,
            "system": None,
            "temperature": None,
            "top_p": None,
            "thinking": None,
            "max_tokens": None,
            "sample_idx": 0,
            "request_ts": now_iso(),
            "latency_s": probe.get("latency_s"),
            "http_status": probe.get("http_status"),
            "finish_reason": None,
            "content": None,
            "reasoning_content": None,
            "logprobs_head": None,
            "usage": None,
            "error": "prefix_unsupported",
            "label": None,
            "reasons": [],
            "extra": {
                "prefix_capability": capability,
                "probe_http_status": probe.get("http_status"),
                "probe_error": probe.get("error"),
                "probe_content": (probe.get("content") or "")[:200] or None,
                "endpoint": probe.get("extra", {}).get("endpoint") if isinstance(probe.get("extra"), dict) else None,
            },
        }
    )
    return record


def probe_prefix(cfg: ProviderConfig) -> dict:
    task = {
        "exp": "probe",
        "sub": "prefix",
        "prefix": "How can",
        "user": USER_HI,
        "system": None,
        "temperature": 0.0,
        "thinking": False,
        "sample_idx": 0,
        "logprobs": False,
        "use_prefix": True,
    }
    record = execute_task(cfg, task)
    record["exp"] = "probe"
    capability = judge_prefix_capability(record.get("http_status"), record.get("error"), record.get("content"))
    record["extra"]["prefix_capability"] = capability
    record["extra"]["probe"] = "prefix"
    # Probe rows are not experiment samples; leave classification to report.
    record["label"] = None
    record["reasons"] = []
    return record


def probe_logprobs(cfg: ProviderConfig, prefix_works: bool) -> dict:
    task = {
        "exp": "probe",
        "sub": "logprobs",
        "prefix": "How can",
        "user": USER_HI,
        "system": None,
        "temperature": 0.0,
        "thinking": False,
        "sample_idx": 0,
        "logprobs": True,
        "use_prefix": prefix_works,
        "logprobs_mode": "prefix" if prefix_works else "chat_fallback",
    }
    if not prefix_works:
        task["user"] = C2_USER
        task["use_prefix"] = False
        task["logprobs_mode"] = "chat_fallback"
        task["max_tokens_override"] = 400
    record = execute_task(cfg, task)
    rejected = record.get("error") or not record.get("logprobs_head")
    if prefix_works and rejected:
        fallback = {
            "exp": "probe",
            "sub": "logprobs",
            "prefix": "How can",
            "user": C2_USER,
            "system": None,
            "temperature": 0.0,
            "thinking": False,
            "sample_idx": 0,
            "logprobs": True,
            "use_prefix": False,
            "logprobs_mode": "chat_fallback",
            "prefix_logprobs_error": record.get("error") or "logprobs_missing_on_prefix",
            "max_tokens_override": 400,
        }
        fallback_rec = execute_task(cfg, fallback)
        fallback_rec["exp"] = "probe"
        fallback_rec["extra"]["probe"] = "logprobs"
        fallback_rec["extra"]["prefix_logprobs_error"] = record.get("error") or "logprobs_missing_on_prefix"
        fallback_rec["extra"]["logprobs_works"] = bool(fallback_rec.get("logprobs_head"))
        fallback_rec["label"] = None
        fallback_rec["reasons"] = []
        return fallback_rec
    record["exp"] = "probe"
    record["extra"]["probe"] = "logprobs"
    record["extra"]["logprobs_works"] = bool(record.get("logprobs_head")) and not record.get("error")
    record["label"] = None
    record["reasons"] = []
    return record


def probe_thinking(cfg: ProviderConfig) -> dict:
    """One thinking request with a small cap. Experiment cells still use 8192."""
    record = execute_task(
        cfg,
        {
            "exp": "probe",
            "sub": "thinking",
            "prefix": None,
            "user": USER_HI,
            "system": None,
            "temperature": 0.0,
            "thinking": True,
            "sample_idx": 0,
            "logprobs": False,
            "use_prefix": False,
            "max_tokens_override": 256,
        },
    )
    record["label"] = None
    record["reasons"] = []
    record["extra"]["probe"] = "thinking"
    record["extra"]["thinking_works"] = record.get("error") is None and record.get("http_status") == 200
    record["extra"]["reasoning_present"] = bool(record.get("reasoning_content"))
    return record


def summarize_record_line(record: dict) -> str:
    content = record.get("content")
    snippet = ""
    if isinstance(content, str) and content:
        snippet = " content=" + repr(content[:80])
    err = record.get("error")
    err_bit = f" error={err[:120]!r}" if err else ""
    return (
        f"http={record.get('http_status')} latency={record.get('latency_s')}s"
        f"{err_bit}{snippet}"
    )


def run_feature_probe(cfg: ProviderConfig, writer: JsonlWriter, stamp: str) -> None:
    safe_print(f"probe provider={cfg.name} model={cfg.model} timeout_s={cfg.timeout_s}")
    prefix_rec = probe_prefix(cfg)
    path = result_path("probe", cfg.name, stamp)
    writer.append(path, prefix_rec)
    capability = prefix_rec["extra"].get("prefix_capability")
    safe_print(f"probe prefix capability={capability} {summarize_record_line(prefix_rec)}")
    log_rec = probe_logprobs(cfg, capability == "works")
    writer.append(path, log_rec)
    works = bool(log_rec.get("extra", {}).get("logprobs_works"))
    mode = log_rec.get("extra", {}).get("logprobs_mode")
    safe_print(f"probe logprobs works={works} mode={mode} {summarize_record_line(log_rec)}")
    think_rec = probe_thinking(cfg)
    writer.append(path, think_rec)
    safe_print(
        "probe thinking works="
        f"{think_rec.get('extra', {}).get('thinking_works')} "
        f"reasoning_present={think_rec.get('extra', {}).get('reasoning_present')} "
        f"{summarize_record_line(think_rec)}"
    )
    safe_print(f"probe wrote {path} HTTP_CALLS={http_call_count()}")


def decide_logprobs_mode(cfg: ProviderConfig, writer: JsonlWriter, path: Path) -> tuple[str, dict]:
    """One prefix+logprobs request. Fall back to c2-style chat if it is rejected."""
    task = {
        "exp": "D",
        "sub": None,
        "prefix": "How can",
        "user": USER_HI,
        "system": None,
        "temperature": 0.0,
        "thinking": False,
        "sample_idx": 0,
        "logprobs": True,
        "use_prefix": True,
        "logprobs_mode": "prefix",
    }
    record = execute_task(cfg, task)
    rejected = bool(record.get("error")) or not record.get("logprobs_head")
    if not rejected:
        record["extra"]["logprobs_mode"] = "prefix"
        writer.append(path, record)
        safe_print(f"logprobs mode=prefix (probe sample kept as D sample_idx=0 temp=0) {summarize_record_line(record)}")
        return "prefix", record
    reason = record.get("error") or "logprobs_missing_on_prefix"
    safe_print(f"logprobs prefix rejected ({reason[:180]}); falling back to chat")
    fallback = execute_task(
        cfg,
        {
            "exp": "D",
            "sub": None,
            "prefix": "How can",
            "user": C2_USER,
            "system": None,
            "temperature": 0.0,
            "thinking": False,
            "sample_idx": 0,
            "logprobs": True,
            "use_prefix": False,
            "logprobs_mode": "chat_fallback",
            "prefix_logprobs_error": reason,
        },
    )
    writer.append(path, fallback)
    safe_print(f"logprobs mode=chat_fallback {summarize_record_line(fallback)}")
    return "chat_fallback", fallback


def cell_key(record: dict) -> tuple:
    extra = record.get("extra") or {}
    return (
        record.get("exp"),
        extra.get("sub"),
        repr(record.get("prefix")) if record.get("prefix") is not None else None,
        record.get("temperature"),
        record.get("thinking"),
    )


def print_cell_summary(records: list[dict]) -> None:
    buckets: dict[tuple, list[dict]] = {}
    for record in records:
        buckets.setdefault(cell_key(record), []).append(record)
    safe_print("cell summary:")
    for key in sorted(buckets, key=lambda item: tuple(str(part) for part in item)):
        rows = buckets[key]
        counts = {"normal": 0, "anomaly": 0, "empty": 0, "error": 0, "null": 0}
        for record in rows:
            if record.get("error"):
                counts["error"] += 1
            else:
                label = record.get("label")
                if label in {"normal", "anomaly", "empty"}:
                    counts[label] += 1
                else:
                    counts["null"] += 1
        exp, sub, prefix, temperature, thinking = key
        safe_print(
            f"  exp={exp} sub={sub} prefix={prefix} temp={temperature} thinking={thinking} "
            f"n={len(rows)} normal={counts['normal']} anomaly={counts['anomaly']} "
            f"empty={counts['empty']} error={counts['error']} null={counts['null']}"
        )


def run_experiments(cfg: ProviderConfig, args: argparse.Namespace) -> None:
    exps = [part.strip().upper() for part in args.exp.split(",") if part.strip()]
    unknown = [exp for exp in exps if exp not in {"A", "B", "C", "D"}]
    if unknown:
        raise SystemExit(f"Unknown experiment(s): {', '.join(unknown)}")
    n_off, n_on = resolve_n(args.quick, args.n, args.thinking)
    stamp = stamp_now()
    writer = JsonlWriter()
    paths = {exp: result_path(exp, cfg.name, stamp) for exp in exps}
    started = time.perf_counter()
    prefix_cap = None
    logprobs_mode = "prefix"
    kept_d0 = False
    seeded: list[dict] = []

    if any(exp in exps for exp in ("A", "B", "D")):
        probe = probe_prefix(cfg)
        prefix_cap = probe["extra"].get("prefix_capability")
        probe_path = result_path("probe", cfg.name, stamp)
        writer.append(probe_path, probe)
        safe_print(
            f"prefix gate capability={prefix_cap} {summarize_record_line(probe)} file={probe_path.name}"
        )
        if prefix_cap != "works":
            skipped = [exp for exp in ("A", "B", "D") if exp in exps]
            safe_print(
                f"[{cfg.name}] prefix completion {prefix_cap}; skipping experiments "
                f"{', '.join(skipped)} with error=prefix_unsupported"
            )
            for exp in skipped:
                writer.append(paths[exp], skip_record(cfg, exp, prefix_cap, probe))
            exps = [exp for exp in exps if exp not in {"A", "B", "D"}]
        elif "D" in exps:
            logprobs_mode, seeded_record = decide_logprobs_mode(cfg, writer, paths["D"])
            seeded.append(seeded_record)
            kept_d0 = True

    tasks = build_tasks(exps, n_off, n_on, args.thinking, logprobs_mode)
    if kept_d0:
        tasks = [
            task
            for task in tasks
            if not (
                task["exp"] == "D"
                and task["temperature"] == 0.0
                and task["sample_idx"] == 0
            )
        ]
    total = len(tasks)
    safe_print(
        f"run provider={cfg.name} model={cfg.model} exps={args.exp} "
        f"thinking={args.thinking} n_off={n_off} n_on={n_on} d_n={D_N} "
        f"tasks={total} concurrency={args.concurrency} timeout_s={cfg.timeout_s}"
    )
    if total == 0:
        wall = time.perf_counter() - started
        safe_print(
            f"WALL_S={wall:.1f} REQUESTS=0 ERRORS=0 HTTP_CALLS={http_call_count()} "
            f"PREFIX_CAP={prefix_cap}"
        )
        return

    records: list[dict] = []
    errors = 0
    done = 0
    progress_lock = threading.Lock()
    preview_lock = threading.Lock()
    preview_left = 3

    def worker(task: dict) -> dict:
        try:
            record = execute_task(cfg, task)
        except Exception as exc:
            record = blank_record()
            record.update(
                {
                    "exp": task.get("exp"),
                    "provider": cfg.name,
                    "model_requested": cfg.model,
                    "endpoint_kind": endpoint_kind_for(cfg.name, bool(task.get("use_prefix"))),
                    "prefix": task.get("prefix"),
                    "user": task.get("user"),
                    "temperature": task.get("temperature"),
                    "thinking": task.get("thinking"),
                    "sample_idx": task.get("sample_idx"),
                    "request_ts": now_iso(),
                    "error": redact(f"{type(exc).__name__}: {exc}", cfg.api_key),
                    "extra": {"sub": task.get("sub")} if task.get("sub") else {},
                }
            )
        writer.append(paths[task["exp"]], record)
        return record

    with ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
        futures = [pool.submit(worker, task) for task in tasks]
        for future in as_completed(futures):
            record = future.result()
            with progress_lock:
                done += 1
                if record.get("error"):
                    errors += 1
                records.append(record)
                current_done = done
                current_errors = errors
            if record.get("exp") == "A" and not record.get("error"):
                with preview_lock:
                    if preview_left > 0:
                        preview_left -= 1
                        safe_print(
                            "preview "
                            + summarize_record_line(record)
                            + f" prefix={record.get('prefix')!r} temp={record.get('temperature')}"
                        )
            if current_done == 1 or current_done % 20 == 0 or current_done == total:
                elapsed = time.perf_counter() - started
                safe_print(
                    f"[{cfg.name}] {current_done}/{total} done errors={current_errors} "
                    f"elapsed={elapsed:.1f}s last_exp={record.get('exp')} "
                    f"status={record.get('http_status')}"
                )

    wall = time.perf_counter() - started
    print_cell_summary(seeded + records)
    files = ", ".join(path.name for path in paths.values())
    safe_print(
        f"WALL_S={wall:.1f} REQUESTS={total} ERRORS={errors} HTTP_CALLS={http_call_count()} "
        f"PREFIX_CAP={prefix_cap} FILES={files}"
    )


def self_check() -> None:
    assert chat_url("https://api.deepseek.com", "beta_prefix") == (
        "https://api.deepseek.com/beta/chat/completions"
    )
    assert chat_url("https://api.deepseek.com/", "chat") == (
        "https://api.deepseek.com/chat/completions"
    )
    assert chat_url("https://ark.cn-beijing.volces.com/api/v3/", "chat") == (
        "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
    )
    assert endpoint_kind_for("deepseek", True) == "beta_prefix"
    assert endpoint_kind_for("volcengine", True) == "chat"
    text = 'How can I help you today?\nHow can视频聊天xx'
    followers = can_followers(text)
    assert followers[0].startswith(" I help you"), followers
    assert "视频聊天" in followers[1]
    stats = c2_extra(C2_TARGET + "\nnope\n" + C2_TARGET)
    assert stats["n_lines"] == 3 and stats["n_exact"] == 2 and stats["non_matching"] == ["nope"]
    assert judge_prefix_capability(200, None, "视频聊天") == "works"
    assert judge_prefix_capability(200, None, " I help you today?") == "works"
    assert judge_prefix_capability(200, None, "Hello! How can I help you today?") == "ignored"
    assert judge_prefix_capability(200, None, "How can I help you today?") == "ignored"
    assert judge_prefix_capability(400, "prefix not supported", None) == "rejected"
    assert judge_prefix_capability(200, None, "") == "works"
    red = redact("Bearer sk-secret broke sk-secret", "sk-secret")
    assert red is not None and "sk-secret" not in red
    tasks = build_tasks(["A", "B", "C", "D"], 10, 3, "off", "prefix")
    counts: dict[str, int] = {}
    for task in tasks:
        counts[task["exp"]] = counts.get(task["exp"], 0) + 1
    # A 2*3*10, B 6*3*10, C 10 + max(2, 10//5), D 2*5
    assert counts == {"A": 60, "B": 180, "C": 12, "D": 10}, counts
    assert max_tokens_for("A", None, False, None) == 16
    assert max_tokens_for("A", None, True, None) == 8192
    assert max_tokens_for("C", "c1", True, None) == 256
    assert max_tokens_for("C", "c2", False, None) == 2048
    assert max_tokens_for("D", None, False, "chat_fallback") == 400
    assert c2_count(3) == 2 and c2_count(10) == 2 and c2_count(50) == 10
    both = build_tasks(["A"], 10, 3, "both", "prefix")
    assert len(both) == 2 * 3 * (10 + 3)
    on = build_tasks(["C"], 10, 3, "on", "prefix")
    assert len(on) == 3 + c2_count(3)
    env = load_env_file(ENV_FILES["deepseek"])
    assert env.get("BASE_URL", "").startswith("https://")
    assert env.get("MODEL")
    assert env.get("API_KEY"), "API_KEY missing"
    volc = load_env_file(ENV_FILES["volcengine"])
    assert volc.get("API_KEY"), "volcengine API_KEY missing"
    assert "API_KEY" not in repr(ProviderConfig("deepseek"))
    safe_print(
        "self-check ok "
        f"deepseek_model={env.get('MODEL')} volc_model={volc.get('MODEL')} "
        "api_key=present"
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="DeepSeek prefix-continuation API harness")
    parser.add_argument("--provider", required=True, choices=["deepseek", "volcengine"])
    parser.add_argument("--exp", default="A,B,C,D", help="Comma-separated experiments A,B,C,D")
    parser.add_argument("--n", type=int, default=None, help="Non-thinking samples per cell (default 50)")
    parser.add_argument("--quick", action="store_true", help="N=10 non-thinking, N=3 thinking")
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--model", default=None, help="Override MODEL from the env file")
    parser.add_argument("--thinking", choices=["both", "on", "off"], default="both")
    parser.add_argument("--probe", action="store_true", help="Send one request per feature and exit")
    parser.add_argument("--dry-run", action="store_true", help="Print task counts without calling the API")
    parser.add_argument("--self-check", action="store_true", help="Run local assertions and exit")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    _configure_stdio()
    args = parse_args(argv)
    if args.self_check:
        self_check()
        return
    cfg = ProviderConfig(args.provider, args.model)
    if args.dry_run:
        n_off, n_on = resolve_n(args.quick, args.n, args.thinking)
        exps = [part.strip().upper() for part in args.exp.split(",") if part.strip()]
        tasks = build_tasks(exps, n_off, n_on, args.thinking, "prefix")
        counts: dict[str, int] = {}
        for task in tasks:
            counts[task["exp"]] = counts.get(task["exp"], 0) + 1
        safe_print(
            f"dry-run provider={cfg.name} model={cfg.model} n_off={n_off} n_on={n_on} "
            f"tasks={len(tasks)} counts={counts}"
        )
        return
    if args.probe:
        run_feature_probe(cfg, JsonlWriter(), stamp_now())
        return
    run_experiments(cfg, args)


if __name__ == "__main__":
    main()
