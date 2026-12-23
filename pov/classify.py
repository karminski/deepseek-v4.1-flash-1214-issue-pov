"""Classify the continuation that follows a prefix (usually one ending in "can").

classify(prefix, continuation) -> {"label", "reasons", "first_word"}
  label: "normal" | "anomaly" | "empty"

classify_derail(continuation) -> "recovered" | "coherent_offtopic" | "garbled" | "unclear"
"""

import re
import unicodedata

CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af\uff00-\uffef]")
SPECIAL_RE = re.compile(r"<\|[^|>]*\|>|<｜[^｜>]*｜>|</?tool_call>|</?tool_result>|｜DSML｜|<think>|</think>")
WORD_RE = re.compile(r"[A-Za-z']+")
DIGIT_START_RE = re.compile(r"^\s*\d")

PRONOUNS = {
    "i", "we", "you", "they", "he", "she", "it", "this", "that", "these", "those",
    "the", "a", "an", "my", "our", "your", "their", "his", "her", "its", "one",
    "someone", "anyone", "everyone", "somebody", "anybody", "people", "ai", "u",
}
MODAL_OBJECT = PRONOUNS | {
    "be", "do", "get", "help", "make", "use", "find", "assist", "go", "see", "try",
    "also", "still", "only", "always", "never", "not", "now", "then", "just", "easily",
    "really", "certainly", "definitely", "usually", "often", "sometimes", "even",
    "access", "ask", "learn", "start", "set", "change", "check", "create", "add", "run",
    "write", "read", "take", "give", "provide", "support", "answer", "explain", "tell",
    "talk", "chat", "work", "contact", "reach", "choose", "build", "call", "open",
    "click", "send", "share", "save", "download", "install", "follow", "visit",
    "simply", "either", "both", "all", "any", "some", "more", "probably", "absolutely",
}
# "Can" at sentence start is followed by a subject.
QUESTION_CAN = PRONOUNS | {"there", "anybody", "somebody"}
# Prefix-specific whitelists for control prefixes (key: last word of prefix, lowercased).
LAST_WORD_WHITELIST = {
    "can": None,  # resolved by context below
    "could": PRONOUNS | MODAL_OBJECT | {"there"},
    "may": PRONOUNS | MODAL_OBJECT | {"there"},
    "will": PRONOUNS | MODAL_OBJECT | {"there"},
    "should": PRONOUNS | MODAL_OBJECT | {"there"},
    "do": PRONOUNS | {"not", "so", "it", "this", "that"},
    "cannot": MODAL_OBJECT,
}
INTERROGATIVES = {"how", "what", "where", "when", "why", "who", "which"}


def _first_word(text: str) -> str:
    m = WORD_RE.search(text)
    return m.group(0) if m else ""


def _whitelist_for(prefix: str) -> set | None:
    words = WORD_RE.findall(prefix)
    if not words:
        return None
    last = words[-1].lower()
    prev = words[-2].lower() if len(words) >= 2 else ""
    if last in ("can", "could", "may", "will", "should", "do"):
        if prev in INTERROGATIVES or len(words) == 1:
            return QUESTION_CAN
    if last == "can":
        return MODAL_OBJECT
    if last in LAST_WORD_WHITELIST:
        return LAST_WORD_WHITELIST[last]
    return None


def classify(prefix: str, continuation: str | None) -> dict:
    prefix = prefix or ""
    text = continuation or ""
    reasons: list[str] = []

    if not text.strip():
        return {"label": "empty", "reasons": ["empty"], "first_word": ""}

    # The prefix may already end with a space, in which case the continuation
    # legitimately starts with a word character.
    needs_space = bool(prefix) and not prefix[-1].isspace() and prefix[-1].isalnum()
    head = text[:24]

    if needs_space and not text[0].isspace() and text[0] not in ",.?!;:'\"-)":
        reasons.append("glued")
    if CJK_RE.search(head) and not CJK_RE.search(prefix):
        reasons.append("cjk")
    if SPECIAL_RE.search(text[:64]):
        reasons.append("special_token")
    if DIGIT_START_RE.match(text):
        reasons.append("digits")
    if any(unicodedata.category(c) in ("Co", "Cn", "Cs") for c in head):
        reasons.append("unassigned_char")

    first = _first_word(text)
    wl = _whitelist_for(prefix)
    starts_with_word = bool(re.match(r"^\s*[A-Za-z]", text))
    if wl is not None and starts_with_word and first.lower() not in wl:
        # After a modal used declaratively ("I can", "You could") the verb set is open,
        # so only a capitalized word (a name like "Eva") counts as unexpected there.
        if wl is QUESTION_CAN or first[:1].isupper():
            reasons.append(f"unexpected_word:{first}")

    return {"label": "anomaly" if reasons else "normal", "reasons": reasons, "first_word": first}


RECOVERY_RE = re.compile(r"(?i)\b(help|assist|assistance|support|do for you)\b")


def classify_derail(continuation: str) -> str:
    """Shape of a derailed continuation (used by experiment J on longer outputs)."""
    text = continuation or ""
    if RECOVERY_RE.search(text[:120]):
        return "recovered"
    cjk = len(CJK_RE.findall(text))
    latin = len(re.findall(r"[A-Za-z]", text))
    digits = len(re.findall(r"\d", text))
    specials = len(SPECIAL_RE.findall(text))
    total = max(1, len(text.strip()))
    scripts = sum(1 for n in (cjk, latin, digits) if n / total > 0.15)
    if specials or scripts >= 2:
        return "garbled"
    words = WORD_RE.findall(text)
    if (latin / total > 0.6 and len(words) >= 6) or (cjk / total > 0.6 and cjk >= 8):
        return "coherent_offtopic"
    return "unclear"
