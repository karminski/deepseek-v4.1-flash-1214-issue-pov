# Factual diff: DeepSeek-V4.1-Flash-1017 vs DeepSeek-V4.1-Flash-1214

- Fetch time: `2026-12-15T22:07:22.987566+08:00`
- Comparison rule: raw observations and diffs only.
- `DeepSeek-V4.1-Flash-1017` (1017)
  - API source: cache
  - API fetched this run: False
  - commit sha: `08c8657f02291e11b6f6b63e0e16014f8e748518`
  - API lastModified: `2026-11-10T02:22:56.000Z`
  - API note: huggingface.co:443 unreachable at this run; reused cached HF API payload (includes commit sha)
- `DeepSeek-V4.1-Flash-1214` (1214)
  - API source: cache
  - API fetched this run: False
  - commit sha: `1589ebaad349c28fa53ee02584ff0b48c1728522`
  - API lastModified: `2026-12-14T15:00:11.000Z`
  - API note: huggingface.co:443 unreachable at this run; reused cached HF API payload (includes commit sha)
- File URLs: Hugging Face `resolve/main` when `huggingface.co:443` connects, otherwise ModelScope `resolve/master`. Per-file `source` is recorded below.
- huggingface.co:443 reachable during this run: False
- Raw downloads: `results/s1/1017/` and `results/s1/1214/`. Existing non-empty files were reused.

## File set
- files in 1017 API list: 84
- files in 1214 API list: 85
- weight shard filenames in the union: 48
- shard filenames only in 1017: none
- shard filenames only in 1214: none
- non-weight filenames only in 1017: none
- non-weight filenames only in 1214: ['assets/dsv41_pareto.png']
- shard filenames present in both lists: 48
- Weight shard payloads were not byte-compared. Headers are compared in section 4.

## 1. Non-weight files
`identical` means raw bytes are equal. `changed` means both sides exist and raw bytes differ.

| file | status | bytes 1017 | bytes 1214 |
| --- | --- | ---: | ---: |
| `tokenizer.json` | identical | 6367257 | 6367257 |
| `tokenizer_config.json` | identical | 801 | 801 |
| `chat_template.jinja` | changed | 16722 | 17077 |
| `config.json` | identical | 3311 | 3311 |
| `inference/config.json` | identical | 1982 | 1982 |
| `inference/engram.py` | identical | 8138 | 8138 |
| `inference/model.py` | identical | 61669 | 61669 |
| `inference/generate.py` | changed | 8722 | 8781 |
| `inference/kernel.py` | identical | 23790 | 23790 |
| `inference/convert.py` | identical | 9458 | 9458 |
| `encoding/encoding.py` | changed | 37962 | 43858 |
| `encoding/test_encoding.py` | changed | 22449 | 24139 |
| `model.safetensors.index.json` | changed | 7470294 | 7470294 |
| `.gitattributes` | changed | 1594 | 1604 |
| `LICENSE` | identical | 1084 | 1084 |
| `README.md` | changed | 5231 | 5784 |
| `assets/dsv41_pareto.png` | only-in-1214 |  | 243913 |
| `encoding/README.md` | changed | 12164 | 12901 |
| `encoding/tests/test_input_1.json` | identical | 2761 | 2761 |
| `encoding/tests/test_input_2.json` | identical | 527 | 527 |
| `encoding/tests/test_input_3.json` | identical | 2554 | 2554 |
| `encoding/tests/test_input_4.json` | identical | 712 | 712 |
| `encoding/tests/test_input_5.json` | identical | 1143 | 1143 |
| `encoding/tests/test_output_1.txt` | identical | 2476 | 2476 |
| `encoding/tests/test_output_2.txt` | identical | 294 | 294 |
| `encoding/tests/test_output_3.txt` | identical | 2481 | 2481 |
| `encoding/tests/test_output_4.txt` | identical | 574 | 574 |
| `encoding/tests/test_output_5.txt` | identical | 408 | 408 |
| `inference/README.md` | identical | 2029 | 2029 |
| `inference/examples/example.txt` | identical | 332 | 332 |
| `inference/examples/example_harmony.json` | identical | 2156 | 2156 |
| `inference/examples/images/carrots.jpeg` | identical | 212495 | 212495 |
| `inference/examples/images/corn.jpeg` | identical | 56122 | 56122 |
| `inference/image_processor.py` | changed | 7699 | 7927 |
| `inference/requirements.txt` | identical | 98 | 98 |
| `inference/run.sh` | identical | 1759 | 1759 |
| `inference/vision.py` | identical | 4457 | 4457 |

### Diffs
Identical files are not expanded.

### `chat_template.jinja`
- summary status: changed
- 1017: bytes=16722 sha256=`95b7033a693b321ceaefb6f89ad07d1e0cf2b095305711f934a4ac649456739d` source=cache
- 1214: bytes=17077 sha256=`fdcec095c496ddd4f7bf5272d906814a2f59c781a9a5075feefa6eae337b9910` source=cache
- first differing byte offset: 6995
- newline census 1017: CRLF=0 LF=275 bare_CR=0
- newline census 1214: CRLF=0 LF=278 bare_CR=0
- unified diff logical lines: 30 (added 5, removed 2, excluding headers).
```diff
--- a/1017/chat_template.jinja
+++ b/1214/chat_template.jinja
@@ -98,7 +98,7 @@
     {%- endif -%}
     {%- set prev = mns.list[-1] if mns.list else none -%}
     {%- if msg.role == "tool" -%}
-        {%- set tblock = {"type": "tool_result", "tool_use_id": msg.get("tool_call_id", ""), "content": joined_text(content) if is_blocks else (content or "")} -%}
+        {%- set tblock = {"type": "tool_result", "tool_use_id": msg.get("tool_call_id", ""), "content": content if is_blocks else (content or "")} -%}
         {%- if prev is not none and prev.role == "user" -%}
             {%- set mns.list = mns.list[:-1] + [dict(prev, content_blocks=prev.content_blocks + [tblock])] -%}
         {%- else -%}
@@ -187,6 +187,7 @@
 {%- for m in msgs -%}
     {%- set idx = loop.index0 -%}
     {%- set content = m.get("content") -%}
+    {%- if m.role != "user" and content is not string and m.get("content_blocks") -%}{%- set content = m.content_blocks -%}{%- endif -%}
     {%- if content is iterable and content is not string and content is not mapping -%}{%- set content = joined_text(content) -%}{%- endif -%}
 
     {%- if idx == 0 -%}
@@ -216,7 +217,9 @@
                 {%- if tc is iterable and tc is not string and tc is not mapping -%}
                     {%- set sub = namespace(parts=[]) -%}
                     {%- for s in tc -%}
-                        {%- if s.type == "text" -%}{%- set sub.parts = sub.parts + [s.get("text", "")] -%}
+                        {%- if s.type == "text" -%}
+                            {%- if IMG in (s.get("text") or "") -%}{{- raise_exception("Text block contains image placeholder " ~ IMG ~ ". Images should be separate content blocks.") -}}{%- endif -%}
+                            {%- set sub.parts = sub.parts + [s.get("text") or ""] -%}
                         {%- elif s.type in ["image", "image_url"] -%}{%- set sub.parts = sub.parts + [IMG] -%}
                         {%- else -%}{%- set sub.parts = sub.parts + ["[Unsupported " ~ s.type ~ "]"] -%}
                         {%- endif -%}
```

### `inference/generate.py`
- summary status: changed
- 1017: bytes=8722 sha256=`8668d67f7d108e32b90d50cb0d8606889ceb2219bfe95741d84e22f70768e9f0` source=cache
- 1214: bytes=8781 sha256=`6ebc1484a2d5506255d1111687b7f1c27a3ff8434319d074be4dc1ece3088a80` source=cache
- first differing byte offset: 552
- newline census 1017: CRLF=0 LF=218 bare_CR=0
- newline census 1214: CRLF=0 LF=220 bare_CR=0
- unified diff logical lines: 27 (added 3, removed 1, excluding headers).
```diff
--- a/1017/inference/generate.py
+++ b/1214/inference/generate.py
@@ -21,6 +21,7 @@
     parse_message_from_completion_text,
     parse_tagged_text,
     to_json,
+    tokenize_prompt,
 )
 from image_processor import TEXT, prepare_vl_inputs
 
@@ -83,6 +84,7 @@
         toks = toks[prompt_lens[i] : prompt_lens[i] + max_new_tokens]
         if eos_id in toks:
             toks = toks[: toks.index(eos_id)]
+        toks.append(eos_id)
         completion_tokens.append(toks)
     return completion_tokens
 
@@ -153,7 +155,7 @@
                 messages.clear()
                 continue
             messages.append({"role": "user", "content": prompt})
-            prompt_tokens = tokenizer.encode(encode_messages(messages, thinking_mode=thinking_mode))
+            prompt_tokens = tokenize_prompt(encode_messages(messages, thinking_mode=thinking_mode), tokenizer)
             completion_tokens = generate(model, [prompt_tokens], max_new_tokens, tokenizer.eos_token_id)
             completion = tokenizer.decode(completion_tokens[0])
             print(completion)
```

### `encoding/encoding.py`
- summary status: changed
- 1017: bytes=37962 sha256=`13231c592e958fb39e2af6001dae69d90e7a36b265702b9b390236fb387599e2` source=cache
- 1214: bytes=43858 sha256=`bd194ea0bb5f65f0ceb16d9c7264edcc78e7abfee39b3722d943813626c5487f` source=cache
- first differing byte offset: 874
- newline census 1017: CRLF=0 LF=990 bare_CR=0
- newline census 1214: CRLF=0 LF=1126 bare_CR=0
- unified diff logical lines: 399 (added 180, removed 44, excluding headers).
```diff
--- a/1017/encoding/encoding.py
+++ b/1214/encoding/encoding.py
@@ -17,10 +17,12 @@
    of appending the assistant generation header.
 """
 
-from typing import Any, Dict, List, Union, Optional, Tuple
 import copy
 import json
 import re
+from functools import lru_cache
+from string import Formatter
+from typing import Any, Dict, Iterable, List, Optional, Tuple, Union
 
 # ============================================================
 # Special Tokens
@@ -50,6 +52,140 @@
 }
 VALID_TASKS = set(DS_TASK_SP_TOKENS.keys())
 
+
+class _Prompt(str):
+    """Keep template control-token boundaries without changing the prompt text."""
+
+    special_spans: Tuple[Tuple[int, int], ...]
+
+    def __new__(
+        cls,
+        text: str,
+        special_spans: Tuple[Tuple[int, int], ...] = (),
+    ) -> "_Prompt":
+        result = super().__new__(cls, text)
+        result.special_spans = special_spans
+        return result
+
+    def __add__(self, other: str) -> "_Prompt":
+        if not isinstance(other, str):
+            return NotImplemented
+        return _join_prompts([self, other])
+
+    def __radd__(self, other: str) -> "_Prompt":
+        if not isinstance(other, str):
+            return NotImplemented
+        return _join_prompts([other, self])
+
+
+def _join_prompts(parts: Iterable[str], separator: str = "") -> _Prompt:
+    texts: List[str] = []
+    spans: List[Tuple[int, int]] = []
+    offset = 0
+    for part in parts:
+        if texts:
+            offset += len(separator)
+        if isinstance(part, _Prompt):
+            spans.extend((start + offset, end + offset) for start, end in part.special_spans)
+        texts.append(part)
+        offset += len(part)
+    return _Prompt(separator.join(texts), tuple(spans))
+
+
+def _special(text: str) -> _Prompt:
+    return _Prompt(text, ((0, len(text)),) if text else ())
+
+
+def _format_prompt(template: str, **values: object) -> _Prompt:
+    parts: List[str] = []
+    for literal, field, format_spec, conversion in Formatter().parse(template):
+        parts.append(literal)
+        if field is not None:
+            assert not format_spec and conversion is None
+            value = values[field]
+            parts.append(value if isinstance(value, _Prompt) else format(value, ""))
+    return _join_prompts(parts)
+
+
+_GROUNDING_TOKENS = (
+    "<｜/polygon｜>",
+    "<｜polygon｜>",
+    "<｜/point｜>",
+    "<｜point｜>",
+    "<｜/box｜>",
+    "<｜box｜>",
+    "<｜/ref｜>",
+    "<｜ref｜>",
+)
+_GROUNDING_PATTERN = re.compile("|".join(re.escape(token) for token in _GROUNDING_TOKENS))
+
+
+def _assistant_content(text: str) -> _Prompt:
+    # These eight grounding markers can be generated and passed back by the assistant.
+    spans = list(text.special_spans) if isinstance(text, _Prompt) else []
+    spans.extend(match.span() for match in _GROUNDING_PATTERN.finditer(text))
+    return _Prompt(text, tuple(sorted(spans)))
+
+
+def _strip_input_spans(value: Any) -> Any:
+    """Discard caller-supplied control annotations in already-copied message data."""
+    if isinstance(value, _Prompt):
+        return str(value)
+    if isinstance(value, dict):
+        for key, item in value.items():
+            value[key] = _strip_input_spans(item)
+    elif isinstance(value, list):
+        for index, item in enumerate(value):
+            value[index] = _strip_input_spans(item)
+    return value
+
+
+@lru_cache(maxsize=2)
+def _literal_tokenizer(backend: Any, _model_vocab_size: int, _added_token_count: int) -> Tuple[Any, Dict[str, int]]:
+    # Both counts are part of the cache key, so vocabulary additions invalidate the snapshot.
+    # Keep only two backend copies; do not attach caches to caller-owned tokenizer objects.
+    data = json.loads(backend.to_str())
+    special_ids = {token["content"]: token["id"] for token in data["added_tokens"]}
+    data["added_tokens"] = []
+    # HF batch encoding can leave these enabled. Never pad/truncate individual slices.
+    data["padding"] = None
+    data["truncation"] = None
+    return type(backend).from_str(json.dumps(data, ensure_ascii=False)), special_ids
+
+
+def tokenize_prompt(prompt: str, tokenizer: Any) -> List[int]:
+    """Tokenize an intact encode_messages/encode_case result with a fast tokenizer.
+
+    Template markers retain their IDs; same-named text in user input and tool results
+    is encoded as ordinary text. Converting or serializing the prompt to a plain str
+    loses these boundaries and is rejected. The tokenizer is not modified.
+    """
+    if not isinstance(prompt, _Prompt):
+        raise TypeError("Use the intact prompt returned by encode_messages() or encode_case()")
+    backend = getattr(tokenizer, "backend_tokenizer", None)
+    if backend is None:
+        raise TypeError("tokenize_prompt requires a Hugging Face fast tokenizer")
+    # Including added tokens in get_vocab_size merges the entire vocabulary on every call.
+    # Model size and the small added-token table provide the same invalidation without that scan.
+    plain, special_ids = _literal_tokenizer(
+        backend,
+        backend.get_vocab_size(with_added_tokens=False),
+        len(backend.get_added_tokens_decoder()),
+    )
+    token_ids: List[int] = []
+    cursor = 0
+    for start, end in prompt.special_spans:
+        if start > cursor:
+            token_ids.extend(plain.encode(prompt[cursor:start], add_special_tokens=False).ids)
+        token = prompt[start:end]
+        if token not in special_ids:
+            raise ValueError(f"Tokenizer does not define control token {token!r}")
+        token_ids.append(special_ids[token])
+        cursor = end
+    if cursor < len(prompt):
+        token_ids.extend(plain.encode(prompt[cursor:], add_special_tokens=False).ids)
+    return token_ids
+
 # ============================================================
 # Templates
 # ============================================================
@@ -81,7 +217,7 @@
         return json.dumps(value, ensure_ascii=True)
 
 
-def tools_from_openai_format(tools):
+def tools_from_openai_format(tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
     """Extract function definitions with namespace-qualified names."""
     functions = []
     for tool in tools:
@@ -121,7 +257,7 @@
     return name if namespace is None else f"{namespace}::{name}"
 
 
-def tool_calls_from_openai_format(tool_calls):
+def tool_calls_from_openai_format(tool_calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
     """Convert OpenAI-format tool calls to internal format."""
     calls = []
     for tool_call in tool_calls:
@@ -136,7 +272,7 @@
     return calls
 
 
-def tool_calls_to_openai_format(tool_calls):
+def tool_calls_to_openai_format(tool_calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
     """Convert internal tool calls to OpenAI format."""
     calls = []
     for tool_call in tool_calls:
@@ -191,7 +327,7 @@
     merged: List[Dict[str, Any]] = []
 
     for msg in messages:
-        msg = copy.deepcopy(msg)
+        msg = _strip_input_spans(copy.deepcopy(msg))
         role = msg.get("role")
 
         if role == "tool":
@@ -331,7 +467,7 @@
             new_blocks.append(block)
             continue
         if _is_image_block(block):
-            new_blocks.append({"type": "text", "text": image_placeholder})
+            new_blocks.append({"type": "text", "text": _special(image_placeholder)})
             images.append(_extract_image(block))
         elif block.get("type") == "tool_result" and isinstance(block.get("content"), list):
             block = copy.copy(block)
@@ -374,7 +510,7 @@
     processed: List[Dict[str, Any]] = []
     images: List[Dict[str, Any]] = []
     for msg in messages:
-        msg = copy.deepcopy(msg)
+        msg = _strip_input_spans(copy.deepcopy(msg))
         _validate_no_image_sp_tokens(msg)
 
         if isinstance(msg.get("content"), list) and "content_blocks" not in msg:
@@ -390,7 +526,7 @@
                     for block in msg["content_blocks"]
                     if isinstance(block, dict) and block.get("type") == "text"
                 ]
-                msg["content"] = "\n\n".join(texts)
+                msg["content"] = _join_prompts(texts, "\n\n")
 
         processed.append(msg)
     return processed, images
@@ -510,14 +646,14 @@
     """Render tool schemas into the V4.1 system prompt format."""
     tools_json = [to_json(t) for t in tools]
 
-    return TOOLS_TEMPLATE.format(
+    return _format_prompt(TOOLS_TEMPLATE,
         tool_schemas="\n".join(tools_json),
-        dsml_token=dsml_token,
+        dsml_token=_special(dsml_token),
         tc_block_name=tool_calls_block_name,
         tool_call_tag_name=tool_call_tag_name,
         tool_parameter_tag_name=tool_parameter_tag_name,
-        thinking_start_token=thinking_start_token,
-        thinking_end_token=thinking_end_token,
+        thinking_start_token=_special(thinking_start_token),
+        thinking_end_token=_special(thinking_end_token),
     )
 
 
@@ -544,15 +680,15 @@
             arguments = {"arguments": tool_call["arguments"]}
 
     for k, v in arguments.items():
-        P_dsml_strs.append(p_dsml_template.format(
-            dsml_token=dsml_token,
+        P_dsml_strs.append(_format_prompt(p_dsml_template,
+            dsml_token=_special(dsml_token),
             tool_parameter_tag_name=tool_parameter_tag_name,
-            key=k,
+            key=_assistant_content(str(k)),
             is_str="true" if isinstance(v, str) else "false",
-            value=v if isinstance(v, str) else to_json(v),
+            value=_assistant_content(v if isinstance(v, str) else to_json(v)),
         ))
 
-    return "\n".join(P_dsml_strs)
+    return _join_prompts(P_dsml_strs, "\n")
 
 
 # ============================================================
@@ -615,21 +751,21 @@
     reasoning_effort_prompt = render_reasoning_effort(index, thinking_mode, reasoning_effort)
     # System token leads the conversation when there is a reasoning effort prompt
     # or the first message is a system message.
-    prompt = SYSTEM_SP_TOKEN if index == 0 and (reasoning_effort_prompt or role == "system") else ""
+    prompt = _special(SYSTEM_SP_TOKEN if index == 0 and (reasoning_effort_prompt or role == "system") else "")
     prompt += reasoning_effort_prompt
 
     if role == "system":
         if index > 0:
             # Mid-conversation system message
-            prompt += SYSTEM_SP_TOKEN
-        prompt += system_msg_template.format(content=content or "")
+            prompt += _special(SYSTEM_SP_TOKEN)
+        prompt += _format_prompt(system_msg_template, content=content or "")
         if tools:
             prompt += "\n\n" + render_tools(tools)
         if response_format:
             prompt += "\n\n" + response_format_template.format(schema=to_json(response_format))
 
     elif role == "user":
-        prompt += USER_SP_TOKEN
+        prompt += _special(USER_SP_TOKEN)
 
         # Handle content blocks (tool results mixed with text)
         content_blocks = msg.get("content_blocks")
@@ -648,16 +784,16 @@
                                 text_parts.append(b.get("text", ""))
                             else:
                                 text_parts.append(f"[Unsupported {b.get('type')}]")
-                        tool_content = "\n\n".join(text_parts)
-                    parts.append(tool_output_template.format(content=tool_content))
+                        tool_content = _join_prompts(text_parts, "\n\n")
+                    parts.append(_format_prompt(tool_output_template, content=tool_content))
                 else:
                     parts.append(f"[Unsupported {block_type}]")
-            prompt += "\n\n".join(parts)
+            prompt += _join_prompts(parts, "\n\n")
         else:
             prompt += content or ""
```

Truncated to 300 of 399 diff lines.

### `encoding/test_encoding.py`
- summary status: changed
- 1017: bytes=22449 sha256=`288b79c9ea7d018ae03b0dd3e54a8220cc3a2df1ff97f59907e75ed8112765d6` source=cache
- 1214: bytes=24139 sha256=`df2ac146c17a2fcab17143a3fa7b756a4b272f3b6eb9f6d92ca2a4d9252c2058` source=cache
- first differing byte offset: 237
- newline census 1017: CRLF=0 LF=652 bare_CR=0
- newline census 1214: CRLF=0 LF=682 bare_CR=0
- unified diff logical lines: 320 (added 145, removed 115, excluding headers).
```diff
--- a/1017/encoding/test_encoding.py
+++ b/1214/encoding/test_encoding.py
@@ -8,20 +8,21 @@
 import copy
 import json
 from pathlib import Path
+from types import SimpleNamespace
 from typing import Any
 
 import pytest
+from tokenizers import Tokenizer
 
 import encoding as enc
 from encoding import (
     IMAGE_PLACEHOLDER,
     SYSTEM_SP_TOKEN,
     encode_messages,
+    merge_tool_messages,
     parse_message_from_completion_text,
     render_message,
-    merge_tool_messages,
 )
-
 
 REASONING_EFFORT_TEMPLATE = (
     SYSTEM_SP_TOKEN + "Reasoning Effort: {budget} "
@@ -244,7 +245,7 @@
     assert prompt == '<｜begin▁of▁sentence｜><｜User｜>hello<｜Assistant｜></think>'
 
 
-@pytest.mark.parametrize("effort", [-1, 0, 101, "medium"])
+@pytest.mark.parametrize("effort", [-1, 0, 101, "medium", "xhigh"])
 def test_v41_rejects_out_of_range_or_unknown_reasoning_effort(
     effort: Any,
 ) -> None:
@@ -374,136 +375,48 @@
 
 
 # ============================================================
-# Tool namespaces
-# ============================================================
-
-@pytest.mark.parametrize("location", ["tool", "function"])
-@pytest.mark.parametrize("namespace", ["search", {"name": "search", "description": "Search tools."}])
-def test_v41_renders_namespaced_tool_schemas(location: str, namespace: Any) -> None:
-    tool = make_tool()
-    target = tool if location == "tool" else tool["function"]
-    target["namespace"] = namespace
-    original = copy.deepcopy(tool)
-
-    prompt = encode_messages(
-        [{"role": "system", "content": "system", "tools": [tool]}],
-        thinking_mode="chat",
-    )
-
-    schema = dict(make_tool()["function"], name="search::lookup")
-    if isinstance(namespace, dict):
-        schema["description"] = "Search tools.\nLook up a value"
-    assert json.dumps(schema) in prompt
-    assert '"namespace":' not in prompt
-    assert tool == original
-
-
-@pytest.mark.parametrize("thinking_mode", ["chat", "thinking"])
-@pytest.mark.parametrize("location", ["tool", "function", "qualified_name"])
-def test_v41_namespaced_tool_calls_roundtrip(thinking_mode: str, location: str) -> None:
-    messages = make_tool_call_messages()
-    call = messages[1]["tool_calls"][0]
-    if location == "qualified_name":
-        call["function"]["name"] = "search::lookup"
-    else:
-        target = call if location == "tool" else call["function"]
-        target["namespace"] = "search"
-    original = copy.deepcopy(messages)
-
-    expected = V41_TOOL_CALL_OUTPUT.replace('name="lookup"', 'name="search::lookup"')
-    if thinking_mode == "chat":
-        expected = expected.split("</think>", 1)[1]
-    assert render_message(1, messages, thinking_mode=thinking_mode) == expected
-
-    parsed = parse_message_from_completion_text(expected, thinking_mode=thinking_mode)
-    assert parsed["tool_calls"] == [{
-        "type": "function",
-        "namespace": "search",
-        "function": {
-            "name": "lookup",
-            "arguments": '{"query": "value", "limit": 2}',
-        },
-    }]
-    assert encode_messages(
-        [parsed], thinking_mode=thinking_mode, context=messages[:1]
-    ) == expected
-    assert messages == original
-
-
-def test_v41_keeps_same_named_tools_in_separate_namespaces() -> None:
+# Multi-turn flow
+# ============================================================
+
+def test_v41_tool_namespaces_roundtrip() -> None:
     tools, calls = [], []
     for namespace in (None, "search", "files"):
         tool = make_tool()
-        call = {
-            "type": "function",
-            "function": {"name": "lookup", "arguments": '{"query":"value"}'},
-        }
-        if namespace is not None:
-            tool["namespace"] = {"name": namespace}
+        call = make_tool_call_messages()[1]["tool_calls"][0]
+        if namespace == "search":
+            tool["namespace"] = {"name": namespace, "description": "Search tools."}
             call["namespace"] = namespace
+        elif namespace == "files":
+            tool["function"]["namespace"] = namespace
+            call["function"]["namespace"] = namespace
         tools.append(tool)
         calls.append(call)
-
     messages = [
         {"role": "system", "content": "system", "tools": tools},
         {"role": "user", "content": "question"},
         {"role": "assistant", "content": "summary", "tool_calls": calls},
     ]
+    original = copy.deepcopy(messages)
+
     prompt = encode_messages(messages, thinking_mode="chat")
     for name in ("lookup", "search::lookup", "files::lookup"):
         assert f'"name": "{name}"' in prompt
         assert f'<｜DSML｜ invoke name="{name}">' in prompt
+    assert json.dumps("Search tools.\nLook up a value") in prompt
 
     completion = render_message(2, messages, thinking_mode="chat")
     parsed = parse_message_from_completion_text(completion, thinking_mode="chat")
-    assert "namespace" not in parsed["tool_calls"][0]
-    assert [call.get("namespace") for call in parsed["tool_calls"]] == [None, "search", "files"]
-    assert all(call["function"]["name"] == "lookup" for call in parsed["tool_calls"])
-
-
-def test_v41_does_not_duplicate_a_qualified_namespace() -> None:
-    tool = make_tool()
-    tool["function"]["name"] = "search::lookup"
-    tool["namespace"] = {"name": "search", "description": "Search tools."}
-    schema = enc.tools_from_openai_format([tool])[0]
-    assert schema["name"] == "search::lookup"
-    assert schema["description"] == "Search tools.\nLook up a value"
-
-    messages = make_tool_call_messages()
-    call = messages[1]["tool_calls"][0]
-    call["function"]["name"] = "search::lookup"
-    call["namespace"] = "search"
-    assert render_message(1, messages, thinking_mode="thinking") == (
-        V41_TOOL_CALL_OUTPUT.replace('name="lookup"', 'name="search::lookup"')
-    )
-
-
-@pytest.mark.parametrize(
-    ("name", "namespace", "error"),
-    [
-        ("search::lookup", "files", "Conflicting tool namespaces"),
-        ("search::nested::lookup", None, "Tool name must not contain"),
-        ("lookup", "search::nested", "Tool namespace must not contain"),
-    ],
-)
-def test_v41_rejects_ambiguous_tool_namespaces(name: str, namespace: Any, error: str) -> None:
-    tool = make_tool()
-    tool["function"]["name"] = name
-    tool["namespace"] = namespace
-    with pytest.raises(AssertionError, match=error):
-        enc.tools_from_openai_format([tool])
-
-    messages = make_tool_call_messages()
-    call = messages[1]["tool_calls"][0]
-    call["function"]["name"] = name
-    call["namespace"] = namespace
-    with pytest.raises(AssertionError, match=error):
-        render_message(1, messages, thinking_mode="thinking")
-
-
-# ============================================================
-# Multi-turn flow
-# ============================================================
+    assert [(call.get("namespace"), call["function"]["name"]) for call in parsed["tool_calls"]] == [
+        (None, "lookup"),
+        ("search", "lookup"),
+        ("files", "lookup"),
+    ]
+    assert all(
+        json.loads(call["function"]["arguments"]) == {"query": "value", "limit": 2} for call in parsed["tool_calls"]
+    )
+    assert encode_messages([parsed], thinking_mode="chat", context=messages[:2]) == completion
+    assert messages == original
+
 
 def test_v41_drop_thinking_without_tools() -> None:
     messages = [
@@ -647,6 +560,123 @@
     assert prompt.endswith('<｜Assistant｜></think>')
 
 
+@pytest.fixture(scope="module")
+def tokenizer() -> SimpleNamespace:
+    # Exercise the shipped tokenizer through the fast-tokenizer backend interface.
+    return SimpleNamespace(
+        backend_tokenizer=Tokenizer.from_file(str(ENCODING_DIR.parent / "tokenizer.json"))
+    )
+
+
+def test_literal_user_tokens_keep_template_boundaries(tokenizer: SimpleNamespace) -> None:
+    prompt = encode_messages(
+        [{"role": "user", "content": "Explain <think>, ｜DSML｜ and <｜ref｜>."}],
+        thinking_mode="chat",
+    )
+    token_ids = enc.tokenize_prompt(prompt, tokenizer)
+
+    assert token_ids[0] == 0  # The template BOS is still a control token.
+    assert token_ids[-2:] == [128804, 128822]  # Assistant header and </think>.
+    assert not {128821, 128825, 129278}.intersection(token_ids)
+    assert tokenizer.backend_tokenizer.decode(token_ids, skip_special_tokens=False) == prompt
+
+
+def test_tokenization_ignores_backend_batch_padding_and_truncation(tokenizer: SimpleNamespace) -> None:
+    configured = SimpleNamespace(backend_tokenizer=Tokenizer.from_str(tokenizer.backend_tokenizer.to_str()))
+    configured.backend_tokenizer.enable_padding(length=16, pad_id=2)
+    configured.backend_tokenizer.enable_truncation(max_length=2)
+    prompt = encode_messages(
+        [{"role": "user", "content": "one two three four five six"}],
+        thinking_mode="chat",
+    )
+
+    assert enc.tokenize_prompt(prompt, configured) == enc.tokenize_prompt(prompt, tokenizer)
+    # The caller can still use its original batch configuration after prompt encoding.
+    assert configured.backend_tokenizer.padding is not None
+    assert configured.backend_tokenizer.truncation is not None
+
+
+def test_previous_prompt_can_be_inspected_as_literal_input(tokenizer: SimpleNamespace) -> None:
+    previous = encode_messages([{"role": "user", "content": "hello"}], thinking_mode="chat")
+    prompt = encode_messages(
+        [
+            {"role": "user", "content": previous},
+            {"role": "assistant", "content": "acknowledged"},
+            {"role": "tool", "content": previous},
+        ],
+        thinking_mode="chat",
+    )
+    token_ids = enc.tokenize_prompt(prompt, tokenizer)
+
+    # The quoted prompt is ordinary user/tool text, not another set of role delimiters.
+    assert token_ids.count(0) == 1
+    assert token_ids.count(128803) == 2
+    assert token_ids.count(128804) == 2
+    assert tokenizer.backend_tokenizer.decode(token_ids, skip_special_tokens=False) == prompt
+
+
+def test_grounding_tokens_are_preserved_only_in_assistant_content(tokenizer: SimpleNamespace) -> None:
+    text = "<｜ref｜>item<｜/ref｜> <think> ｜DSML｜"
+    prompt = encode_messages(
+        [
+            {"role": "user", "content": text},
+            {
+                "role": "assistant",
+                "content": "<｜box｜>1,2<｜/box｜>",
+                "tool_calls": [
+                    {
+                        "id": "call_1",
+                        "type": "function",
+                        "function": {
+                            "name": "lookup",
+                            "arguments": json.dumps({"target": text}, ensure_ascii=False),
+                        },
+                    }
+                ],
+            },
+            {"role": "tool", "tool_call_id": "call_1", "content": text},
+        ],
+        thinking_mode="chat",
+    )
+    token_ids = enc.tokenize_prompt(prompt, tokenizer)
+
+    # User/tool-result text remains literal; the assistant answer and arguments keep grounding IDs.
+    assert all(token_ids.count(token_id) == 1 for token_id in (129275, 129276, 129277, 129278))
+    assert 128821 not in token_ids
+    assert 128825 in token_ids  # Generated DSML delimiters remain control tokens.
+    assert tokenizer.backend_tokenizer.decode(token_ids, skip_special_tokens=False) == prompt
+
+
+def test_literal_tokenization_preserves_real_image_placeholders(tokenizer: SimpleNamespace) -> None:
+    prompt, images = enc.encode_case(
+        {
+            "messages": [
+                {
+                    "role": "user",
+                    "content": [
+                        {"type": "text", "text": "Compare <think> and <｜ref｜>:"},
+                        {"type": "image_url", "image_url": {"url": "red.png"}},
+                        {"type": "image_url", "image_url": {"url": "blue.png"}},
+                    ],
+                },
+                {
```

Truncated to 300 of 320 diff lines.

### `model.safetensors.index.json`
- summary status: changed
- 1017: bytes=7470294 sha256=`74b0686a3d2891980d5e303251b075a3bccae2c2ff650747db2620a649b98fa8` source=cache
- 1214: bytes=7470294 sha256=`defec104573adef334cdd62afa003f4b939dbfdd5b027c1b429b040a6972e05e` source=modelscope
- first differing byte offset: 230
- newline census 1017: CRLF=0 LF=96091 bare_CR=0
- newline census 1214: CRLF=0 LF=96091 bare_CR=0
- Semantic index comparison is in section 3.
unified diff skipped: size 7470294 vs 7470294 bytes exceeds 1500000

### `.gitattributes`
- summary status: changed
- 1017: bytes=1594 sha256=`ed873bb9e14080be645f511c16c90a303e6112d92f8a8b50d6bbc60eeae45453` source=cache
- 1214: bytes=1604 sha256=`54069b819281ccc79645e6ae7c49d9ccb5f34aa44710a33ecb2fdfe094c433b8` source=cache
- first differing byte offset: 1519
- newline census 1017: CRLF=0 LF=36 bare_CR=0
- newline census 1214: CRLF=0 LF=37 bare_CR=0
- unified diff logical lines: 9 (added 2, removed 1, excluding headers).
```diff
--- a/1017/.gitattributes
+++ b/1214/.gitattributes
@@ -33,4 +33,5 @@
 *.zip filter=lfs diff=lfs merge=lfs -text
 *.zst filter=lfs diff=lfs merge=lfs -text
 *tfevents* filter=lfs diff=lfs merge=lfs -text
-inference/examples/images/carrots.jpeg filter=lfs diff=lfs merge=lfs -text
+*.png filter=lfs diff=lfs merge=lfs -text
+*.jpeg filter=lfs diff=lfs merge=lfs -text
```

### `README.md`
- summary status: changed
- 1017: bytes=5231 sha256=`b72b796e4f4c739eca5d0ad360a7679b39118ca7eb64891f7151a527b292c42a` source=cache
- 1214: bytes=5784 sha256=`7bbd2351cfab0b658fa449b00d7a8c6b776484cf4dcd7cafc08924a972945263` source=cache
- first differing byte offset: 105
- newline census 1017: CRLF=0 LF=102 bare_CR=0
- newline census 1214: CRLF=0 LF=100 bare_CR=0
- README hunks and nearest markdown headings:
- hunk `@@ -4,7 +4,7 @@` under 1017 heading `(before first heading)` / 1214 heading `(before first heading)`
- hunk `@@ -36,37 +36,35 @@` under 1017 heading `# DeepSeek-V4.1-Flash-1017` / 1214 heading `# DeepSeek-V4.1-Flash-1214`
- unified diff logical lines: 66 (added 18, removed 20, excluding headers).
```diff
--- a/1017/README.md
+++ b/1214/README.md
@@ -4,7 +4,7 @@
 pipeline_tag: image-text-to-text
 ---
 
-# DeepSeek-V4.1-Flash-1017
+# DeepSeek-V4.1-Flash-1214
 
 <!-- markdownlint-disable first-line-h1 -->
 <!-- markdownlint-disable html -->
@@ -36,37 +36,35 @@
   </a>
 </div>
 
-<p align="center">
-  <a href="https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/DeepSeek_V41_Tech_Report.pdf"><b>Technical Report</b> 👁️</a>
-</p>
-
 ## Introduction
 
-**DeepSeek-V4.1-Flash-1017** is a minor update to [**DeepSeek-V4.1-Flash**](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash), delivering substantial improvements across reasoning, coding, agentic tasks, and visual benchmarks. Alongside these gains, the model reduces task execution time and output length, enabling users to complete tasks faster and at lower cost and advancing the performance–cost Pareto frontier across multiple agent harnesses.
+**DeepSeek-V4.1-Flash-1214** is an upgraded release building on [**DeepSeek-V4.1-Flash**](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) and [**DeepSeek-V4.1-Flash-1017**](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017), systematically addressing key limitations from earlier versions. Across our benchmarks, DeepSeek-V4.1-Flash-1214 achieves overall performance on par with open-source models several times its size, though it still trails leading proprietary models.
 
 <div align="center">
 
-| Benchmark | DS-V4.1-Flash-1017 | DS-V4.1-Flash | K3 | GLM-5.3 | GPT-5.6 Sol | Opus 5 |
+| Benchmark | DS-V4.1-Flash-1214 | DS-V4.1-Flash-1017 | Minimax M4 | Kimi K3.1 Pro | GPT 6.2 Sol | Claude Opus 5.5 |
 | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
-| HLE w/o tools | 42.6 (44.0†) | 36.8 (39.1†) | 43.5 | 42.0† | 44.5 | 56.3 |
-| Terminal-Bench 4.0 | 42.3 | 31.2 | 12.6 | 37.9 | 39.9 | 51.8 |
-| DeepSWE v1.1 | 77.0 | 74.2 | 67.5 | 66.9 | 73.0 | 74.0 |
-| ProgramBench | 29.1 | 20.3 | 17.5 | 19.0 | 23.0 | 37.0 |
-| NL2Repo-Bench | 68.2 | 65.4 | 58.0 | 58.0 | 56.8 | 75.3 |
-| Automation-Bench v1.0.6 | 60.5 | 54.8 | 46.7 | 48.8 | 45.8 | 50.3 |
-| Agents’ Last Exam | 35.4 | 31.8 | 27.6 | 28.5 | 26.7 | 28.6 |
-| Apex Bench v1.1 | 72.1 | 64.6 | 47.8 | 56.6 | 54.3 | 65.8 |
-| Chartography (w/tools) | 83.0 | 78.9 | 68.1 | — | 79.9 | 84.0 |
-| BabyVision (w/tools) | 92.5 | 89.6 | 85.7 | — | 88.9 | 94.1 |
-| ZeroBench-main (w/tools) | 51.0 | 49.0 | 41.0 | — | 53.0 | 52.0 |
+| Terminal-Bench 4.1 | 61.1 | 39.2 | 56.6 | 68.2 | 61.5 | 66.4 |
+| Terminal-Bench Science 0.1 | 46.5 | 11.3 | 42.9 | 38.1 | 67.1 | 63.3 |
+| SWE-sweep | 13.1 | 4.9 | 3.9 | 2.9 | 11.6 | 10.1 |
+| OSWorld V2.1 | 83.3<sup>*</sup> | 74.9<sup>*</sup> | 80.0 | 79.6 | 75.5<sup>*</sup> | 87.2<sup>*</sup> |
+| THU-ResearchMath | 65.7 | 42.7 | 44.3 | 53.9 | 86.2 | 81.3 |
 
 </div>
 
-*† denotes the text-only subset of HLE. We use the Claude Code harness for Terminal-Bench 4.0 and the Mini-SWE-V2 harness for DeepSWE v1.1.*
+_Coding-agent benchmarks for DeepSeek-V4.1-Flash-1214 are evaluated using the Claude Code harness. On OSWorld V2.1, scores marked with <sup>*</sup> are evaluated on the official offline subset (82 tasks without internet access) to prevent models from retrieving answers online; unmarked scores are cited from their respective official reports. THU-ResearchMath is a private benchmark from Tsinghua University comprising 65 research-level mathematics problems._
+
+Compared with DeepSeek-V4.1-Flash-1017, DeepSeek-V4.1-Flash-1214 keeps total output length comparable while using parallel tool calling to substantially reduce tool-call round trips and wait time, dramatically shortening end-to-end task completion time.
+
+<div align="center">
+  <img src="assets/dsv41_pareto.png" width="90%" alt="Performance vs. wall-clock time Pareto frontier on DeepSWE v1.1 and Terminal-Bench 4.1" />
+</div>
+
+*Substantial improvement in the performance–wall-clock time Pareto frontier on coding (DeepSWE v1.1) and long-horizon (Terminal-Bench 4.1) tasks.*
 
 ## Prompt Encoding
 
-This release does not include a Jinja-format chat template. The [`encoding`](encoding/README.md) folder contains a self-contained Python reference implementation (`encoding.py`) with test cases for multi-turn conversations, tool calling, thinking mode, numeric reasoning effort, mid-conversation system messages, and interleaved image content.
+The [`encoding`](encoding/README.md) folder contains a self-contained Python reference implementation (`encoding.py`) with test cases for multi-turn conversations, tool calling, thinking mode, numeric reasoning effort, mid-conversation system messages, and interleaved image content. We also include a Jinja-format chat template ([`chat_template.jinja`](chat_template.jinja)) for reference only; in case of any discrepancy, the `encoding` implementation is authoritative.
 
 For production use, we additionally release [deepseek-recipe](https://github.com/deepseek-ai/deepseek-recipe), a set of Rust libraries with Python bindings that provides the same prompt format as a maintained, protocol-aware toolkit. It converts Messages, Chat Completions, and Responses API requests into the Conversation format, encodes them into DeepSeek V4 and V4.1 prompts or token IDs, and parses model output back into complete or streamed responses — covering thinking, tool calls, images, and generation settings. Model inference, tool execution, and HTTP transport are left to the caller.
 
```

### `assets/dsv41_pareto.png`
- summary status: only-in-1214
- 1017: not in repo file list
- 1214: bytes=243913 sha256=`53ec0bf0ac208bce6575d0964900487cd1896142415c289e7e12776f5a57d258` source=cache

### `encoding/README.md`
- summary status: changed
- 1017: bytes=12164 sha256=`a34a5ca98c65e5b5b2bedd693cc2e18e732fe50192723fb6937ae07219c23739` source=cache
- 1214: bytes=12901 sha256=`f1d7b98f9968bccf38f8c97237eec4c10a3a8f9ad2592063b8db14cd6e26e4ed` source=cache
- first differing byte offset: 1473
- newline census 1017: CRLF=0 LF=305 bare_CR=0
- newline census 1214: CRLF=0 LF=316 bare_CR=0
- README hunks and nearest markdown headings:
- hunk `@@ -29,7 +29,7 @@` under 1017 heading `## Quick start` / 1214 heading `## Quick start`
- hunk `@@ -54,6 +54,17 @@` under 1017 heading `#     "content": "2 + 2 = 4.", "tool_calls": []}` / 1214 heading `#     "content": "2 + 2 = 4.", "tool_calls": []}`
- unified diff logical lines: 29 (added 12, removed 1, excluding headers).
~~~~diff
--- a/1017/encoding/README.md
+++ b/1214/encoding/README.md
@@ -29,7 +29,7 @@
 ## Quick start
 
 ```python
-from encoding import encode_messages, parse_message_from_completion_text
+from encoding import encode_messages, parse_message_from_completion_text, tokenize_prompt
 
 # Text-only conversation
 messages = [
@@ -54,6 +54,17 @@
 #     "content": "2 + 2 = 4.", "tool_calls": []}
 ```
 
+For inference, pass the intact prompt to `tokenize_prompt(prompt, tokenizer)` with
+the model's Hugging Face fast tokenizer. It preserves template control tokens while
+encoding special-token spellings in user text and tool results as ordinary text.
+The eight polygon/point/box/ref markers remain control tokens only in assistant
+content, reasoning, and tool arguments. Genuine image placeholders retain their image ID.
+
+The returned prompt is a `str` subclass carrying control-token boundaries; its
+displayed text is unchanged. Do not convert it to a plain `str`, serialize it, or
+call `tokenizer.encode(prompt)` before inference. `inference/generate.py` uses
+`tokenize_prompt` in both interactive and multimodal paths.
+
 > **Note:** `parse_message_from_completion_text` is designed to handle
 > well-formatted model output only. It does not attempt to correct or recover
 > from malformed output that the model might occasionally generate. For
~~~~

### `inference/image_processor.py`
- summary status: changed
- 1017: bytes=7699 sha256=`482759e3bcc4e9bb5ee582b244cc563f5d0e163d8b48dda91ebb7106e62f9272` source=cache
- 1214: bytes=7927 sha256=`a7879f4e2459d35f23f6aa61d6eaa8d287e8a7c501bfe304864237b18ed2efe6` source=cache
- first differing byte offset: 6195
- newline census 1017: CRLF=0 LF=173 bare_CR=0
- newline census 1214: CRLF=0 LF=176 bare_CR=0
- unified diff logical lines: 23 (added 5, removed 2, excluding headers).
```diff
--- a/1017/inference/image_processor.py
+++ b/1214/inference/image_processor.py
@@ -143,7 +143,7 @@
     Returns (tokens, token_types, image_inputs). Image-span positions carry `args.image_token_id` in
     `tokens` and are distinguished only by `token_types` (TEXT elsewhere). `image_inputs` is None when
     the prompt has no images."""
-    from encoding import IMAGE_PLACEHOLDER
+    from encoding import IMAGE_PLACEHOLDER, _Prompt, tokenize_prompt
 
     # The placeholder is spelled differently across tokenizer revisions, so the id comes from the
     # config; only cross-check it when this tokenizer does know the training-time spelling.
@@ -151,7 +151,10 @@
     placeholder_id = tokenizer.convert_tokens_to_ids(IMAGE_PLACEHOLDER)
     if placeholder_id is not None and placeholder_id != tokenizer.unk_token_id:
         assert placeholder_id == image_token_id, (placeholder_id, image_token_id)
-    prompt_tokens = tokenizer.encode(prompt)
+    # Intact Harmony prompts carry control boundaries; raw preformatted strings retain the legacy path.
+    prompt_tokens: list[int] = (
+        tokenize_prompt(prompt, tokenizer) if isinstance(prompt, _Prompt) else tokenizer.encode(prompt)
+    )
     num_placeholders = sum(token == image_token_id for token in prompt_tokens)
     if num_placeholders != len(images):
         raise ValueError(f"Found {num_placeholders} image tokens but got {len(images)} images")
```

## 2. Tokenizer
- tokenizer.json raw bytes equal: True; sizes 6367257 vs 6367257; sha256 `c90dfa01249db1be4245780a052ede752e1361c612ac6d08e2bdada7d599476b` vs `c90dfa01249db1be4245780a052ede752e1361c612ac6d08e2bdada7d599476b`.
- top-level keys 1017: `['version', 'truncation', 'padding', 'added_tokens', 'normalizer', 'pre_tokenizer', 'post_processor', 'decoder', 'model']`
- top-level keys 1214: `['version', 'truncation', 'padding', 'added_tokens', 'normalizer', 'pre_tokenizer', 'post_processor', 'decoder', 'model']`
- top-level keys only in 1017: none
- top-level keys only in 1214: none
- `version` equal: True; 1017='1.0'; 1214='1.0'
- `truncation` equal: True; 1017=None; 1214=None
- `padding` equal: True; 1017=None; 1214=None
- model.type 1017: 'BPE'
- model fields other than vocab/merges (1017):
```json
{
  "byte_fallback": false,
  "continuing_subword_prefix": null,
  "dropout": null,
  "end_of_word_suffix": null,
  "fuse_unk": false,
  "type": "BPE",
  "unk_token": null
}
```
- vocab 1017: container=dict size=128000 unique_token_strings=128000 unique_ids=128000 min_id=0 max_id=127999 duplicate_token_entries=0 non_int_ids=0
- ids mapping to more than one token string (1017): 0
- model.type 1214: 'BPE'
- model fields other than vocab/merges (1214):
```json
{
  "byte_fallback": false,
  "continuing_subword_prefix": null,
  "dropout": null,
  "end_of_word_suffix": null,
  "fuse_unk": false,
  "type": "BPE",
  "unk_token": null
}
```
- vocab 1214: container=dict size=128000 unique_token_strings=128000 unique_ids=128000 min_id=0 max_id=127999 duplicate_token_entries=0 non_int_ids=0
- ids mapping to more than one token string (1214): 0
- token strings only in 1017 vocab: 0
- token strings only in 1214 vocab: 0
- token strings in both vocabs with different ids: 0
- ids whose token-string list differs: 0
#### Token strings only in 1017
- none
#### Token strings only in 1214
- none
#### Tokens present in both with different ids
- none
#### Ids whose token-string list differs
- none
- merges type 1017=list 1214=list
- merges length 1017=127741 1214=127741
- merges raw-equal: True
#### added_tokens
- added_tokens 1017: type=list length=1283
- added_tokens 1214: type=list length=1283
- added_tokens lists raw-equal: True
- added_tokens duplicate-id or non-dict notes 1017: none
- added_tokens duplicate-id or non-dict notes 1214: none
- added_tokens ids only in 1017: []
- added_tokens ids only in 1214: []
- added_tokens ids present in both whose objects differ: none
- added_tokens id sequence equal: True
- added_tokens content sequence equal: True
- added_tokens content strings only in 1017: []
- added_tokens content strings only in 1214: []
#### normalizer / pre_tokenizer / post_processor / decoder
- `normalizer` parsed-equal: True
- `pre_tokenizer` parsed-equal: True
- `post_processor` parsed-equal: True
- `decoder` parsed-equal: True
#### Requested token strings
Exact key / added_tokens content lookups. `cannot` and `could` are included both with and without a leading space.
- string 'can'
  - 1017 vocab id=9332
  - 1017 added_tokens: not present
  - 1214 vocab id=9332
  - 1214 added_tokens: not present
- string ' can'
  - 1017 vocab: not present
  - 1017 added_tokens: not present
  - 1214 vocab: not present
  - 1214 added_tokens: not present
- string 'Can'
  - 1017 vocab id=12262
  - 1017 added_tokens: not present
  - 1214 vocab id=12262
  - 1214 added_tokens: not present
- string ' Can'
  - 1017 vocab: not present
  - 1017 added_tokens: not present
  - 1214 vocab: not present
  - 1214 added_tokens: not present
- string 'CAN'
  - 1017 vocab id=82261
  - 1017 added_tokens: not present
  - 1214 vocab id=82261
  - 1214 added_tokens: not present
- string ' CAN'
  - 1017 vocab: not present
  - 1017 added_tokens: not present
  - 1214 vocab: not present
  - 1214 added_tokens: not present
- string ' cannot'
  - 1017 vocab: not present
  - 1017 added_tokens: not present
  - 1214 vocab: not present
  - 1214 added_tokens: not present
- string ' could'
  - 1017 vocab: not present
  - 1017 added_tokens: not present
  - 1214 vocab: not present
  - 1214 added_tokens: not present
- string 'cannot'
  - 1017 vocab id=100477
  - 1017 added_tokens: not present
  - 1214 vocab id=100477
  - 1214 added_tokens: not present
- string 'could'
  - 1017 vocab id=50532
  - 1017 added_tokens: not present
  - 1214 vocab id=50532
  - 1214 added_tokens: not present
- string '<tool_call>'
  - 1017 vocab: not present
  - 1017 added_tokens: not present
  - 1214 vocab: not present
  - 1214 added_tokens: not present
#### Literal ▁ / Ġ variants that exist
For each requested string, exact keys were also checked with a leading U+2581 (▁) or GPT-2 Ġ substituted for a leading space, or prefixed when the string has no leading space. Only hits are listed.
- variant 'Ġcan' (from 'can') 1017:
  - vocab id=588
  - added_tokens: not present
- variant 'Ġcan' (from 'can') 1214:
  - vocab id=588
  - added_tokens: not present
- variant 'ĠCan' (from 'Can') 1017:
  - vocab id=3721
  - added_tokens: not present
- variant 'ĠCan' (from 'Can') 1214:
  - vocab id=3721
  - added_tokens: not present
- variant 'ĠCAN' (from 'CAN') 1017:
  - vocab id=36837
  - added_tokens: not present
- variant 'ĠCAN' (from 'CAN') 1214:
  - vocab id=36837
  - added_tokens: not present
- variant 'Ġcannot' (from ' cannot') 1017:
  - vocab id=4800
  - added_tokens: not present
- variant 'Ġcannot' (from ' cannot') 1214:
  - vocab id=4800
  - added_tokens: not present
- variant 'Ġcould' (from ' could') 1017:
  - vocab id=1494
  - added_tokens: not present
- variant 'Ġcould' (from ' could') 1214:
  - vocab id=1494
  - added_tokens: not present
#### Tokens containing 视频聊天
- 1017 count=0
- 1214 count=0
#### Tokens containing the substring tool_call
- 1017 count=0
- 1214 count=0
#### vocab_size fields in config files
- config.json 1017 `$.text_config.vocab_size` = 129280
- config.json 1214 `$.text_config.vocab_size` = 129280
- inference/config.json 1017 `$.vocab_size` = 129280
- inference/config.json 1214 `$.vocab_size` = 129280
- tokenizer_config.json 1017: no key named vocab_size
- tokenizer_config.json 1214: no key named vocab_size

#### tokenizer_config.json
- parsed JSON equal: True
- keys only in 1017: none
- keys only in 1214: none
- The logical-line diff, when the file is small enough, is also in section 1.

## 3. model.safetensors.index.json
- 1017: bytes=7470294 sha256=`74b0686a3d2891980d5e303251b075a3bccae2c2ff650747db2620a649b98fa8` top-level keys=['metadata', 'weight_map']
- 1214: bytes=7470294 sha256=`defec104573adef334cdd62afa003f4b939dbfdd5b027c1b429b040a6972e05e` top-level keys=['metadata', 'weight_map']
- raw bytes equal: False
- metadata 1017: {'total_size': 510286023000}
- metadata 1214: {'total_size': 510286023000}
- metadata.total_size 1017=510286023000 1214=510286023000 equal=True
- metadata keys only in 1017: none
- metadata keys only in 1214: none
- tensor count 1017=96085 1214=96085
- tensors only in 1017: 0
- tensors only in 1214: 0
### Tensors only in 1017, grouped by digit-normalized name
- none
### Tensors only in 1214, grouped by digit-normalized name
- none
- tensors whose shard filename differs: 256
### Shard-assignment changes by name pattern
- `vision.blocks.N.mlp.wN.weight` count=64; model-00001-of-00048.safetensors -> model-00003-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00004-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00013-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00014-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00015-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00016-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00017-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00018-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00019-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00020-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00021-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00022-of-00048.safetensors x 2; 20 further shard pairs
- `vision.blocks.N.normN.weight` count=64; model-00001-of-00048.safetensors -> model-00003-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00004-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00013-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00014-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00015-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00016-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00017-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00018-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00019-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00020-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00021-of-00048.safetensors x 2, model-00001-of-00048.safetensors -> model-00022-of-00048.safetensors x 2; 20 further shard pairs
- `vision.blocks.N.attn.wo.bias` count=32; model-00001-of-00048.safetensors -> model-00003-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00004-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00013-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00014-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00015-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00016-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00017-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00018-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00019-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00020-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00021-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00022-of-00048.safetensors x 1; 20 further shard pairs
- `vision.blocks.N.attn.wo.weight` count=32; model-00001-of-00048.safetensors -> model-00003-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00004-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00013-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00014-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00015-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00016-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00017-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00018-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00019-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00020-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00021-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00022-of-00048.safetensors x 1; 20 further shard pairs
- `vision.blocks.N.attn.wqkv.bias` count=32; model-00001-of-00048.safetensors -> model-00003-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00004-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00013-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00014-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00015-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00016-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00017-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00018-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00019-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00020-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00021-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00022-of-00048.safetensors x 1; 20 further shard pairs
- `vision.blocks.N.attn.wqkv.weight` count=32; model-00001-of-00048.safetensors -> model-00003-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00004-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00013-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00014-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00015-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00016-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00017-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00018-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00019-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00020-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00021-of-00048.safetensors x 1, model-00001-of-00048.safetensors -> model-00022-of-00048.safetensors x 1; 20 further shard pairs

## 4. Safetensors shard headers
Header fetch: HTTP Range `bytes=0-7` (little-endian u64 header length N), then `bytes=8..(8+N-1)` parsed as JSON. Weight bytes were not downloaded.
- 1017 headers fetched: 48 / 48
- 1214 headers fetched: 48 / 48
### Per-shard file size from Content-Range
| shard | bytes 1017 | bytes 1214 | header_len 1017 | header_len 1214 |
| --- | ---: | ---: | ---: | ---: |
| `model-00001-of-00048.safetensors` | 970533624 | 148030088 | 27376 | 640 |
| `model-00002-of-00048.safetensors` | 1323858272 | 1323858272 | 344 | 344 |
| `model-00003-of-00048.safetensors` | 7389759032 | 7415462408 | 258136 | 259112 |
| `model-00004-of-00048.safetensors` | 7389759032 | 7415462408 | 258136 | 259112 |
| `model-00005-of-00048.safetensors` | 7405953784 | 7431657144 | 259096 | 260056 |
| `model-00006-of-00048.safetensors` | 7389759032 | 7415462408 | 258136 | 259112 |
| `model-00007-of-00048.safetensors` | 7389759032 | 7415462408 | 258136 | 259112 |
| `model-00008-of-00048.safetensors` | 7389759032 | 7415462408 | 258136 | 259112 |
| `model-00009-of-00048.safetensors` | 7389759032 | 7415462408 | 258136 | 259112 |
| `model-00010-of-00048.safetensors` | 7389759032 | 7415462408 | 258136 | 259112 |
| `model-00011-of-00048.safetensors` | 7405953784 | 7431657144 | 259096 | 260056 |
| `model-00012-of-00048.safetensors` | 7389759032 | 7415462408 | 258136 | 259112 |
| `model-00013-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00014-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00015-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00016-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00017-of-00048.safetensors` | 7405956128 | 7431659496 | 261440 | 262408 |
| `model-00018-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00019-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00020-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00021-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00022-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00023-of-00048.safetensors` | 7400713088 | 7426416464 | 261280 | 262256 |
| `model-00024-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00025-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00026-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00027-of-00048.safetensors` | 7395337384 | 7421040776 | 260808 | 261800 |
| `model-00028-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00029-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00030-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00031-of-00048.safetensors` | 7395337384 | 7421040776 | 260808 | 261800 |
| `model-00032-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00033-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00034-of-00048.safetensors` | 7389761368 | 7415464752 | 260472 | 261456 |
| `model-00035-of-00048.safetensors` | 7395337384 | 7395337384 | 260808 | 260808 |
| `model-00036-of-00048.safetensors` | 7389761368 | 7389761368 | 260472 | 260472 |
| `model-00037-of-00048.safetensors` | 7389761368 | 7389761368 | 260472 | 260472 |
| `model-00038-of-00048.safetensors` | 7389761368 | 7389761368 | 260472 | 260472 |
| `model-00039-of-00048.safetensors` | 7395337384 | 7395337384 | 260808 | 260808 |
| `model-00040-of-00048.safetensors` | 7389761368 | 7389761368 | 260472 | 260472 |
| `model-00041-of-00048.safetensors` | 7389761368 | 7389761368 | 260472 | 260472 |
| `model-00042-of-00048.safetensors` | 7389761368 | 7389761368 | 260472 | 260472 |
| `model-00043-of-00048.safetensors` | 1323837624 | 1323837624 | 176 | 176 |
| `model-00044-of-00048.safetensors` | 2652728736 | 2652728736 | 84928 | 84928 |
| `model-00045-of-00048.safetensors` | 2573998176 | 2573998176 | 84608 | 84608 |
| `model-00046-of-00048.safetensors` | 2706402896 | 2706402896 | 85616 | 85616 |
| `model-00047-of-00048.safetensors` | 101535150936 | 101535150936 | 656 | 656 |
| `model-00048-of-00048.safetensors` | 101537926640 | 101537926640 | 664 | 664 |
- tensors described by fetched headers: 1017=96085 1214=96085
- duplicate tensor names across 1017 shard headers: 0
- duplicate tensor names across 1214 shard headers: 0
- 1017 index tensors missing from fetched headers: 0; header tensors absent from index: 0
- 1017 index shard vs header shard mismatches: 0
- 1214 index tensors missing from fetched headers: 0; header tensors absent from index: 0
- 1214 index shard vs header shard mismatches: 0
- tensors present in both header sets: 96085
- tensors whose dtype or shape differs: 0
- no dtype or shape differences among tensors present in both header sets.
- tensor names only in 1017 headers: 0
- tensor names only in 1214 headers: 0
### Per-shard __metadata__ values
- 1017: 1 distinct __metadata__ JSON values
  - count=48 value=null
- 1214: 1 distinct __metadata__ JSON values
  - count=48 value=null
- 1017 sum of header data_offsets lengths: 510286023000; tensors missing data_offsets: 0
- 1214 sum of header data_offsets lengths: 510286023000; tensors missing data_offsets: 0
### Composition of `model-00001-of-00048.safetensors`
- 1017 file_size=970533624 (0.970534 GB)
- 1017 header_len N=27376; 8+N=27384
- 1017 tensor count in this shard header: 263
- 1017 sum of (data_offsets[1]-data_offsets[0])=970506240
- 1017 data_offsets min start=0 max end=970506240; file_size-(8+N+max_end)=0; file_size-max_end=27384; min_start-(8+N)=-27384
- 1017 tensors whose data_offsets length differs from dtype*numel: 0
- 1017 tensors in header order:
| tensor | dtype | shape | data_offsets | offset_bytes | dtype_numel_bytes |
| --- | --- | --- | --- | ---: | ---: |
| `aligner.w1.bias` | BF16 | `[5120]` | `[0,10240]` | 10240 | 10240 |
| `aligner.w1.weight` | BF16 | `[5120,9216]` | `[10240,94382080]` | 94371840 | 94371840 |
| `aligner.w2.bias` | BF16 | `[5120]` | `[94382080,94392320]` | 10240 | 10240 |
| `aligner.w2.weight` | BF16 | `[5120,5120]` | `[94392320,146821120]` | 52428800 | 52428800 |
| `vision.blocks.0.attn.wo.bias` | BF16 | `[1024]` | `[146821120,146823168]` | 2048 | 2048 |
| `vision.blocks.0.attn.wo.weight` | BF16 | `[1024,1024]` | `[146823168,148920320]` | 2097152 | 2097152 |
| `vision.blocks.0.attn.wqkv.bias` | BF16 | `[3072]` | `[148920320,148926464]` | 6144 | 6144 |
| `vision.blocks.0.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[148926464,155217920]` | 6291456 | 6291456 |
| `vision.blocks.0.mlp.w1.weight` | BF16 | `[5632,1024]` | `[155217920,166752256]` | 11534336 | 11534336 |
| `vision.blocks.0.mlp.w2.weight` | BF16 | `[1024,2816]` | `[166752256,172519424]` | 5767168 | 5767168 |
| `vision.blocks.0.norm1.weight` | BF16 | `[1024]` | `[172519424,172521472]` | 2048 | 2048 |
| `vision.blocks.0.norm2.weight` | BF16 | `[1024]` | `[172521472,172523520]` | 2048 | 2048 |
| `vision.blocks.1.attn.wo.bias` | BF16 | `[1024]` | `[172523520,172525568]` | 2048 | 2048 |
| `vision.blocks.1.attn.wo.weight` | BF16 | `[1024,1024]` | `[172525568,174622720]` | 2097152 | 2097152 |
| `vision.blocks.1.attn.wqkv.bias` | BF16 | `[3072]` | `[174622720,174628864]` | 6144 | 6144 |
| `vision.blocks.1.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[174628864,180920320]` | 6291456 | 6291456 |
| `vision.blocks.1.mlp.w1.weight` | BF16 | `[5632,1024]` | `[180920320,192454656]` | 11534336 | 11534336 |
| `vision.blocks.1.mlp.w2.weight` | BF16 | `[1024,2816]` | `[192454656,198221824]` | 5767168 | 5767168 |
| `vision.blocks.1.norm1.weight` | BF16 | `[1024]` | `[198221824,198223872]` | 2048 | 2048 |
| `vision.blocks.1.norm2.weight` | BF16 | `[1024]` | `[198223872,198225920]` | 2048 | 2048 |
| `vision.blocks.10.attn.wo.bias` | BF16 | `[1024]` | `[198225920,198227968]` | 2048 | 2048 |
| `vision.blocks.10.attn.wo.weight` | BF16 | `[1024,1024]` | `[198227968,200325120]` | 2097152 | 2097152 |
| `vision.blocks.10.attn.wqkv.bias` | BF16 | `[3072]` | `[200325120,200331264]` | 6144 | 6144 |
| `vision.blocks.10.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[200331264,206622720]` | 6291456 | 6291456 |
| `vision.blocks.10.mlp.w1.weight` | BF16 | `[5632,1024]` | `[206622720,218157056]` | 11534336 | 11534336 |
| `vision.blocks.10.mlp.w2.weight` | BF16 | `[1024,2816]` | `[218157056,223924224]` | 5767168 | 5767168 |
| `vision.blocks.10.norm1.weight` | BF16 | `[1024]` | `[223924224,223926272]` | 2048 | 2048 |
| `vision.blocks.10.norm2.weight` | BF16 | `[1024]` | `[223926272,223928320]` | 2048 | 2048 |
| `vision.blocks.11.attn.wo.bias` | BF16 | `[1024]` | `[223928320,223930368]` | 2048 | 2048 |
| `vision.blocks.11.attn.wo.weight` | BF16 | `[1024,1024]` | `[223930368,226027520]` | 2097152 | 2097152 |
| `vision.blocks.11.attn.wqkv.bias` | BF16 | `[3072]` | `[226027520,226033664]` | 6144 | 6144 |
| `vision.blocks.11.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[226033664,232325120]` | 6291456 | 6291456 |
| `vision.blocks.11.mlp.w1.weight` | BF16 | `[5632,1024]` | `[232325120,243859456]` | 11534336 | 11534336 |
| `vision.blocks.11.mlp.w2.weight` | BF16 | `[1024,2816]` | `[243859456,249626624]` | 5767168 | 5767168 |
| `vision.blocks.11.norm1.weight` | BF16 | `[1024]` | `[249626624,249628672]` | 2048 | 2048 |
| `vision.blocks.11.norm2.weight` | BF16 | `[1024]` | `[249628672,249630720]` | 2048 | 2048 |
| `vision.blocks.12.attn.wo.bias` | BF16 | `[1024]` | `[249630720,249632768]` | 2048 | 2048 |
| `vision.blocks.12.attn.wo.weight` | BF16 | `[1024,1024]` | `[249632768,251729920]` | 2097152 | 2097152 |
| `vision.blocks.12.attn.wqkv.bias` | BF16 | `[3072]` | `[251729920,251736064]` | 6144 | 6144 |
| `vision.blocks.12.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[251736064,258027520]` | 6291456 | 6291456 |
| `vision.blocks.12.mlp.w1.weight` | BF16 | `[5632,1024]` | `[258027520,269561856]` | 11534336 | 11534336 |
| `vision.blocks.12.mlp.w2.weight` | BF16 | `[1024,2816]` | `[269561856,275329024]` | 5767168 | 5767168 |
| `vision.blocks.12.norm1.weight` | BF16 | `[1024]` | `[275329024,275331072]` | 2048 | 2048 |
| `vision.blocks.12.norm2.weight` | BF16 | `[1024]` | `[275331072,275333120]` | 2048 | 2048 |
| `vision.blocks.13.attn.wo.bias` | BF16 | `[1024]` | `[275333120,275335168]` | 2048 | 2048 |
| `vision.blocks.13.attn.wo.weight` | BF16 | `[1024,1024]` | `[275335168,277432320]` | 2097152 | 2097152 |
| `vision.blocks.13.attn.wqkv.bias` | BF16 | `[3072]` | `[277432320,277438464]` | 6144 | 6144 |
| `vision.blocks.13.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[277438464,283729920]` | 6291456 | 6291456 |
| `vision.blocks.13.mlp.w1.weight` | BF16 | `[5632,1024]` | `[283729920,295264256]` | 11534336 | 11534336 |
| `vision.blocks.13.mlp.w2.weight` | BF16 | `[1024,2816]` | `[295264256,301031424]` | 5767168 | 5767168 |
| `vision.blocks.13.norm1.weight` | BF16 | `[1024]` | `[301031424,301033472]` | 2048 | 2048 |
| `vision.blocks.13.norm2.weight` | BF16 | `[1024]` | `[301033472,301035520]` | 2048 | 2048 |
| `vision.blocks.14.attn.wo.bias` | BF16 | `[1024]` | `[301035520,301037568]` | 2048 | 2048 |
| `vision.blocks.14.attn.wo.weight` | BF16 | `[1024,1024]` | `[301037568,303134720]` | 2097152 | 2097152 |
| `vision.blocks.14.attn.wqkv.bias` | BF16 | `[3072]` | `[303134720,303140864]` | 6144 | 6144 |
| `vision.blocks.14.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[303140864,309432320]` | 6291456 | 6291456 |
| `vision.blocks.14.mlp.w1.weight` | BF16 | `[5632,1024]` | `[309432320,320966656]` | 11534336 | 11534336 |
| `vision.blocks.14.mlp.w2.weight` | BF16 | `[1024,2816]` | `[320966656,326733824]` | 5767168 | 5767168 |
| `vision.blocks.14.norm1.weight` | BF16 | `[1024]` | `[326733824,326735872]` | 2048 | 2048 |
| `vision.blocks.14.norm2.weight` | BF16 | `[1024]` | `[326735872,326737920]` | 2048 | 2048 |
| `vision.blocks.15.attn.wo.bias` | BF16 | `[1024]` | `[326737920,326739968]` | 2048 | 2048 |
| `vision.blocks.15.attn.wo.weight` | BF16 | `[1024,1024]` | `[326739968,328837120]` | 2097152 | 2097152 |
| `vision.blocks.15.attn.wqkv.bias` | BF16 | `[3072]` | `[328837120,328843264]` | 6144 | 6144 |
| `vision.blocks.15.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[328843264,335134720]` | 6291456 | 6291456 |
| `vision.blocks.15.mlp.w1.weight` | BF16 | `[5632,1024]` | `[335134720,346669056]` | 11534336 | 11534336 |
| `vision.blocks.15.mlp.w2.weight` | BF16 | `[1024,2816]` | `[346669056,352436224]` | 5767168 | 5767168 |
| `vision.blocks.15.norm1.weight` | BF16 | `[1024]` | `[352436224,352438272]` | 2048 | 2048 |
| `vision.blocks.15.norm2.weight` | BF16 | `[1024]` | `[352438272,352440320]` | 2048 | 2048 |
| `vision.blocks.16.attn.wo.bias` | BF16 | `[1024]` | `[352440320,352442368]` | 2048 | 2048 |
| `vision.blocks.16.attn.wo.weight` | BF16 | `[1024,1024]` | `[352442368,354539520]` | 2097152 | 2097152 |
| `vision.blocks.16.attn.wqkv.bias` | BF16 | `[3072]` | `[354539520,354545664]` | 6144 | 6144 |
| `vision.blocks.16.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[354545664,360837120]` | 6291456 | 6291456 |
| `vision.blocks.16.mlp.w1.weight` | BF16 | `[5632,1024]` | `[360837120,372371456]` | 11534336 | 11534336 |
| `vision.blocks.16.mlp.w2.weight` | BF16 | `[1024,2816]` | `[372371456,378138624]` | 5767168 | 5767168 |
| `vision.blocks.16.norm1.weight` | BF16 | `[1024]` | `[378138624,378140672]` | 2048 | 2048 |
| `vision.blocks.16.norm2.weight` | BF16 | `[1024]` | `[378140672,378142720]` | 2048 | 2048 |
| `vision.blocks.17.attn.wo.bias` | BF16 | `[1024]` | `[378142720,378144768]` | 2048 | 2048 |
| `vision.blocks.17.attn.wo.weight` | BF16 | `[1024,1024]` | `[378144768,380241920]` | 2097152 | 2097152 |
| `vision.blocks.17.attn.wqkv.bias` | BF16 | `[3072]` | `[380241920,380248064]` | 6144 | 6144 |
| `vision.blocks.17.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[380248064,386539520]` | 6291456 | 6291456 |
| `vision.blocks.17.mlp.w1.weight` | BF16 | `[5632,1024]` | `[386539520,398073856]` | 11534336 | 11534336 |
| `vision.blocks.17.mlp.w2.weight` | BF16 | `[1024,2816]` | `[398073856,403841024]` | 5767168 | 5767168 |
| `vision.blocks.17.norm1.weight` | BF16 | `[1024]` | `[403841024,403843072]` | 2048 | 2048 |
| `vision.blocks.17.norm2.weight` | BF16 | `[1024]` | `[403843072,403845120]` | 2048 | 2048 |
| `vision.blocks.18.attn.wo.bias` | BF16 | `[1024]` | `[403845120,403847168]` | 2048 | 2048 |
| `vision.blocks.18.attn.wo.weight` | BF16 | `[1024,1024]` | `[403847168,405944320]` | 2097152 | 2097152 |
| `vision.blocks.18.attn.wqkv.bias` | BF16 | `[3072]` | `[405944320,405950464]` | 6144 | 6144 |
| `vision.blocks.18.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[405950464,412241920]` | 6291456 | 6291456 |
| `vision.blocks.18.mlp.w1.weight` | BF16 | `[5632,1024]` | `[412241920,423776256]` | 11534336 | 11534336 |
| `vision.blocks.18.mlp.w2.weight` | BF16 | `[1024,2816]` | `[423776256,429543424]` | 5767168 | 5767168 |
| `vision.blocks.18.norm1.weight` | BF16 | `[1024]` | `[429543424,429545472]` | 2048 | 2048 |
| `vision.blocks.18.norm2.weight` | BF16 | `[1024]` | `[429545472,429547520]` | 2048 | 2048 |
| `vision.blocks.19.attn.wo.bias` | BF16 | `[1024]` | `[429547520,429549568]` | 2048 | 2048 |
| `vision.blocks.19.attn.wo.weight` | BF16 | `[1024,1024]` | `[429549568,431646720]` | 2097152 | 2097152 |
| `vision.blocks.19.attn.wqkv.bias` | BF16 | `[3072]` | `[431646720,431652864]` | 6144 | 6144 |
| `vision.blocks.19.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[431652864,437944320]` | 6291456 | 6291456 |
| `vision.blocks.19.mlp.w1.weight` | BF16 | `[5632,1024]` | `[437944320,449478656]` | 11534336 | 11534336 |
| `vision.blocks.19.mlp.w2.weight` | BF16 | `[1024,2816]` | `[449478656,455245824]` | 5767168 | 5767168 |
| `vision.blocks.19.norm1.weight` | BF16 | `[1024]` | `[455245824,455247872]` | 2048 | 2048 |
| `vision.blocks.19.norm2.weight` | BF16 | `[1024]` | `[455247872,455249920]` | 2048 | 2048 |
| `vision.blocks.2.attn.wo.bias` | BF16 | `[1024]` | `[455249920,455251968]` | 2048 | 2048 |
| `vision.blocks.2.attn.wo.weight` | BF16 | `[1024,1024]` | `[455251968,457349120]` | 2097152 | 2097152 |
| `vision.blocks.2.attn.wqkv.bias` | BF16 | `[3072]` | `[457349120,457355264]` | 6144 | 6144 |
| `vision.blocks.2.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[457355264,463646720]` | 6291456 | 6291456 |
| `vision.blocks.2.mlp.w1.weight` | BF16 | `[5632,1024]` | `[463646720,475181056]` | 11534336 | 11534336 |
| `vision.blocks.2.mlp.w2.weight` | BF16 | `[1024,2816]` | `[475181056,480948224]` | 5767168 | 5767168 |
| `vision.blocks.2.norm1.weight` | BF16 | `[1024]` | `[480948224,480950272]` | 2048 | 2048 |
| `vision.blocks.2.norm2.weight` | BF16 | `[1024]` | `[480950272,480952320]` | 2048 | 2048 |
| `vision.blocks.20.attn.wo.bias` | BF16 | `[1024]` | `[480952320,480954368]` | 2048 | 2048 |
| `vision.blocks.20.attn.wo.weight` | BF16 | `[1024,1024]` | `[480954368,483051520]` | 2097152 | 2097152 |
| `vision.blocks.20.attn.wqkv.bias` | BF16 | `[3072]` | `[483051520,483057664]` | 6144 | 6144 |
| `vision.blocks.20.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[483057664,489349120]` | 6291456 | 6291456 |
| `vision.blocks.20.mlp.w1.weight` | BF16 | `[5632,1024]` | `[489349120,500883456]` | 11534336 | 11534336 |
| `vision.blocks.20.mlp.w2.weight` | BF16 | `[1024,2816]` | `[500883456,506650624]` | 5767168 | 5767168 |
| `vision.blocks.20.norm1.weight` | BF16 | `[1024]` | `[506650624,506652672]` | 2048 | 2048 |
| `vision.blocks.20.norm2.weight` | BF16 | `[1024]` | `[506652672,506654720]` | 2048 | 2048 |
| `vision.blocks.21.attn.wo.bias` | BF16 | `[1024]` | `[506654720,506656768]` | 2048 | 2048 |
| `vision.blocks.21.attn.wo.weight` | BF16 | `[1024,1024]` | `[506656768,508753920]` | 2097152 | 2097152 |
| `vision.blocks.21.attn.wqkv.bias` | BF16 | `[3072]` | `[508753920,508760064]` | 6144 | 6144 |
| `vision.blocks.21.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[508760064,515051520]` | 6291456 | 6291456 |
| `vision.blocks.21.mlp.w1.weight` | BF16 | `[5632,1024]` | `[515051520,526585856]` | 11534336 | 11534336 |
| `vision.blocks.21.mlp.w2.weight` | BF16 | `[1024,2816]` | `[526585856,532353024]` | 5767168 | 5767168 |
| `vision.blocks.21.norm1.weight` | BF16 | `[1024]` | `[532353024,532355072]` | 2048 | 2048 |
| `vision.blocks.21.norm2.weight` | BF16 | `[1024]` | `[532355072,532357120]` | 2048 | 2048 |
| `vision.blocks.22.attn.wo.bias` | BF16 | `[1024]` | `[532357120,532359168]` | 2048 | 2048 |
| `vision.blocks.22.attn.wo.weight` | BF16 | `[1024,1024]` | `[532359168,534456320]` | 2097152 | 2097152 |
| `vision.blocks.22.attn.wqkv.bias` | BF16 | `[3072]` | `[534456320,534462464]` | 6144 | 6144 |
| `vision.blocks.22.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[534462464,540753920]` | 6291456 | 6291456 |
| `vision.blocks.22.mlp.w1.weight` | BF16 | `[5632,1024]` | `[540753920,552288256]` | 11534336 | 11534336 |
| `vision.blocks.22.mlp.w2.weight` | BF16 | `[1024,2816]` | `[552288256,558055424]` | 5767168 | 5767168 |
| `vision.blocks.22.norm1.weight` | BF16 | `[1024]` | `[558055424,558057472]` | 2048 | 2048 |
| `vision.blocks.22.norm2.weight` | BF16 | `[1024]` | `[558057472,558059520]` | 2048 | 2048 |
| `vision.blocks.23.attn.wo.bias` | BF16 | `[1024]` | `[558059520,558061568]` | 2048 | 2048 |
| `vision.blocks.23.attn.wo.weight` | BF16 | `[1024,1024]` | `[558061568,560158720]` | 2097152 | 2097152 |
| `vision.blocks.23.attn.wqkv.bias` | BF16 | `[3072]` | `[560158720,560164864]` | 6144 | 6144 |
| `vision.blocks.23.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[560164864,566456320]` | 6291456 | 6291456 |
| `vision.blocks.23.mlp.w1.weight` | BF16 | `[5632,1024]` | `[566456320,577990656]` | 11534336 | 11534336 |
| `vision.blocks.23.mlp.w2.weight` | BF16 | `[1024,2816]` | `[577990656,583757824]` | 5767168 | 5767168 |
| `vision.blocks.23.norm1.weight` | BF16 | `[1024]` | `[583757824,583759872]` | 2048 | 2048 |
| `vision.blocks.23.norm2.weight` | BF16 | `[1024]` | `[583759872,583761920]` | 2048 | 2048 |
| `vision.blocks.24.attn.wo.bias` | BF16 | `[1024]` | `[583761920,583763968]` | 2048 | 2048 |
| `vision.blocks.24.attn.wo.weight` | BF16 | `[1024,1024]` | `[583763968,585861120]` | 2097152 | 2097152 |
| `vision.blocks.24.attn.wqkv.bias` | BF16 | `[3072]` | `[585861120,585867264]` | 6144 | 6144 |
| `vision.blocks.24.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[585867264,592158720]` | 6291456 | 6291456 |
| `vision.blocks.24.mlp.w1.weight` | BF16 | `[5632,1024]` | `[592158720,603693056]` | 11534336 | 11534336 |
| `vision.blocks.24.mlp.w2.weight` | BF16 | `[1024,2816]` | `[603693056,609460224]` | 5767168 | 5767168 |
| `vision.blocks.24.norm1.weight` | BF16 | `[1024]` | `[609460224,609462272]` | 2048 | 2048 |
| `vision.blocks.24.norm2.weight` | BF16 | `[1024]` | `[609462272,609464320]` | 2048 | 2048 |
| `vision.blocks.25.attn.wo.bias` | BF16 | `[1024]` | `[609464320,609466368]` | 2048 | 2048 |
| `vision.blocks.25.attn.wo.weight` | BF16 | `[1024,1024]` | `[609466368,611563520]` | 2097152 | 2097152 |
| `vision.blocks.25.attn.wqkv.bias` | BF16 | `[3072]` | `[611563520,611569664]` | 6144 | 6144 |
| `vision.blocks.25.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[611569664,617861120]` | 6291456 | 6291456 |
| `vision.blocks.25.mlp.w1.weight` | BF16 | `[5632,1024]` | `[617861120,629395456]` | 11534336 | 11534336 |
| `vision.blocks.25.mlp.w2.weight` | BF16 | `[1024,2816]` | `[629395456,635162624]` | 5767168 | 5767168 |
| `vision.blocks.25.norm1.weight` | BF16 | `[1024]` | `[635162624,635164672]` | 2048 | 2048 |
| `vision.blocks.25.norm2.weight` | BF16 | `[1024]` | `[635164672,635166720]` | 2048 | 2048 |
| `vision.blocks.26.attn.wo.bias` | BF16 | `[1024]` | `[635166720,635168768]` | 2048 | 2048 |
| `vision.blocks.26.attn.wo.weight` | BF16 | `[1024,1024]` | `[635168768,637265920]` | 2097152 | 2097152 |
| `vision.blocks.26.attn.wqkv.bias` | BF16 | `[3072]` | `[637265920,637272064]` | 6144 | 6144 |
| `vision.blocks.26.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[637272064,643563520]` | 6291456 | 6291456 |
| `vision.blocks.26.mlp.w1.weight` | BF16 | `[5632,1024]` | `[643563520,655097856]` | 11534336 | 11534336 |
| `vision.blocks.26.mlp.w2.weight` | BF16 | `[1024,2816]` | `[655097856,660865024]` | 5767168 | 5767168 |
| `vision.blocks.26.norm1.weight` | BF16 | `[1024]` | `[660865024,660867072]` | 2048 | 2048 |
| `vision.blocks.26.norm2.weight` | BF16 | `[1024]` | `[660867072,660869120]` | 2048 | 2048 |
| `vision.blocks.27.attn.wo.bias` | BF16 | `[1024]` | `[660869120,660871168]` | 2048 | 2048 |
| `vision.blocks.27.attn.wo.weight` | BF16 | `[1024,1024]` | `[660871168,662968320]` | 2097152 | 2097152 |
| `vision.blocks.27.attn.wqkv.bias` | BF16 | `[3072]` | `[662968320,662974464]` | 6144 | 6144 |
| `vision.blocks.27.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[662974464,669265920]` | 6291456 | 6291456 |
| `vision.blocks.27.mlp.w1.weight` | BF16 | `[5632,1024]` | `[669265920,680800256]` | 11534336 | 11534336 |
| `vision.blocks.27.mlp.w2.weight` | BF16 | `[1024,2816]` | `[680800256,686567424]` | 5767168 | 5767168 |
| `vision.blocks.27.norm1.weight` | BF16 | `[1024]` | `[686567424,686569472]` | 2048 | 2048 |
| `vision.blocks.27.norm2.weight` | BF16 | `[1024]` | `[686569472,686571520]` | 2048 | 2048 |
| `vision.blocks.28.attn.wo.bias` | BF16 | `[1024]` | `[686571520,686573568]` | 2048 | 2048 |
| `vision.blocks.28.attn.wo.weight` | BF16 | `[1024,1024]` | `[686573568,688670720]` | 2097152 | 2097152 |
| `vision.blocks.28.attn.wqkv.bias` | BF16 | `[3072]` | `[688670720,688676864]` | 6144 | 6144 |
| `vision.blocks.28.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[688676864,694968320]` | 6291456 | 6291456 |
| `vision.blocks.28.mlp.w1.weight` | BF16 | `[5632,1024]` | `[694968320,706502656]` | 11534336 | 11534336 |
| `vision.blocks.28.mlp.w2.weight` | BF16 | `[1024,2816]` | `[706502656,712269824]` | 5767168 | 5767168 |
| `vision.blocks.28.norm1.weight` | BF16 | `[1024]` | `[712269824,712271872]` | 2048 | 2048 |
| `vision.blocks.28.norm2.weight` | BF16 | `[1024]` | `[712271872,712273920]` | 2048 | 2048 |
| `vision.blocks.29.attn.wo.bias` | BF16 | `[1024]` | `[712273920,712275968]` | 2048 | 2048 |
| `vision.blocks.29.attn.wo.weight` | BF16 | `[1024,1024]` | `[712275968,714373120]` | 2097152 | 2097152 |
| `vision.blocks.29.attn.wqkv.bias` | BF16 | `[3072]` | `[714373120,714379264]` | 6144 | 6144 |
| `vision.blocks.29.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[714379264,720670720]` | 6291456 | 6291456 |
| `vision.blocks.29.mlp.w1.weight` | BF16 | `[5632,1024]` | `[720670720,732205056]` | 11534336 | 11534336 |
| `vision.blocks.29.mlp.w2.weight` | BF16 | `[1024,2816]` | `[732205056,737972224]` | 5767168 | 5767168 |
| `vision.blocks.29.norm1.weight` | BF16 | `[1024]` | `[737972224,737974272]` | 2048 | 2048 |
| `vision.blocks.29.norm2.weight` | BF16 | `[1024]` | `[737974272,737976320]` | 2048 | 2048 |
| `vision.blocks.3.attn.wo.bias` | BF16 | `[1024]` | `[737976320,737978368]` | 2048 | 2048 |
| `vision.blocks.3.attn.wo.weight` | BF16 | `[1024,1024]` | `[737978368,740075520]` | 2097152 | 2097152 |
| `vision.blocks.3.attn.wqkv.bias` | BF16 | `[3072]` | `[740075520,740081664]` | 6144 | 6144 |
| `vision.blocks.3.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[740081664,746373120]` | 6291456 | 6291456 |
| `vision.blocks.3.mlp.w1.weight` | BF16 | `[5632,1024]` | `[746373120,757907456]` | 11534336 | 11534336 |
| `vision.blocks.3.mlp.w2.weight` | BF16 | `[1024,2816]` | `[757907456,763674624]` | 5767168 | 5767168 |
| `vision.blocks.3.norm1.weight` | BF16 | `[1024]` | `[763674624,763676672]` | 2048 | 2048 |
| `vision.blocks.3.norm2.weight` | BF16 | `[1024]` | `[763676672,763678720]` | 2048 | 2048 |
| `vision.blocks.30.attn.wo.bias` | BF16 | `[1024]` | `[763678720,763680768]` | 2048 | 2048 |
| `vision.blocks.30.attn.wo.weight` | BF16 | `[1024,1024]` | `[763680768,765777920]` | 2097152 | 2097152 |
| `vision.blocks.30.attn.wqkv.bias` | BF16 | `[3072]` | `[765777920,765784064]` | 6144 | 6144 |
| `vision.blocks.30.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[765784064,772075520]` | 6291456 | 6291456 |
| `vision.blocks.30.mlp.w1.weight` | BF16 | `[5632,1024]` | `[772075520,783609856]` | 11534336 | 11534336 |
| `vision.blocks.30.mlp.w2.weight` | BF16 | `[1024,2816]` | `[783609856,789377024]` | 5767168 | 5767168 |
| `vision.blocks.30.norm1.weight` | BF16 | `[1024]` | `[789377024,789379072]` | 2048 | 2048 |
| `vision.blocks.30.norm2.weight` | BF16 | `[1024]` | `[789379072,789381120]` | 2048 | 2048 |
| `vision.blocks.31.attn.wo.bias` | BF16 | `[1024]` | `[789381120,789383168]` | 2048 | 2048 |
| `vision.blocks.31.attn.wo.weight` | BF16 | `[1024,1024]` | `[789383168,791480320]` | 2097152 | 2097152 |
| `vision.blocks.31.attn.wqkv.bias` | BF16 | `[3072]` | `[791480320,791486464]` | 6144 | 6144 |
| `vision.blocks.31.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[791486464,797777920]` | 6291456 | 6291456 |
| `vision.blocks.31.mlp.w1.weight` | BF16 | `[5632,1024]` | `[797777920,809312256]` | 11534336 | 11534336 |
| `vision.blocks.31.mlp.w2.weight` | BF16 | `[1024,2816]` | `[809312256,815079424]` | 5767168 | 5767168 |
| `vision.blocks.31.norm1.weight` | BF16 | `[1024]` | `[815079424,815081472]` | 2048 | 2048 |
| `vision.blocks.31.norm2.weight` | BF16 | `[1024]` | `[815081472,815083520]` | 2048 | 2048 |
| `vision.blocks.4.attn.wo.bias` | BF16 | `[1024]` | `[815083520,815085568]` | 2048 | 2048 |
| `vision.blocks.4.attn.wo.weight` | BF16 | `[1024,1024]` | `[815085568,817182720]` | 2097152 | 2097152 |
| `vision.blocks.4.attn.wqkv.bias` | BF16 | `[3072]` | `[817182720,817188864]` | 6144 | 6144 |
| `vision.blocks.4.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[817188864,823480320]` | 6291456 | 6291456 |
| `vision.blocks.4.mlp.w1.weight` | BF16 | `[5632,1024]` | `[823480320,835014656]` | 11534336 | 11534336 |
| `vision.blocks.4.mlp.w2.weight` | BF16 | `[1024,2816]` | `[835014656,840781824]` | 5767168 | 5767168 |
| `vision.blocks.4.norm1.weight` | BF16 | `[1024]` | `[840781824,840783872]` | 2048 | 2048 |
| `vision.blocks.4.norm2.weight` | BF16 | `[1024]` | `[840783872,840785920]` | 2048 | 2048 |
| `vision.blocks.5.attn.wo.bias` | BF16 | `[1024]` | `[840785920,840787968]` | 2048 | 2048 |
| `vision.blocks.5.attn.wo.weight` | BF16 | `[1024,1024]` | `[840787968,842885120]` | 2097152 | 2097152 |
| `vision.blocks.5.attn.wqkv.bias` | BF16 | `[3072]` | `[842885120,842891264]` | 6144 | 6144 |
| `vision.blocks.5.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[842891264,849182720]` | 6291456 | 6291456 |
| `vision.blocks.5.mlp.w1.weight` | BF16 | `[5632,1024]` | `[849182720,860717056]` | 11534336 | 11534336 |
| `vision.blocks.5.mlp.w2.weight` | BF16 | `[1024,2816]` | `[860717056,866484224]` | 5767168 | 5767168 |
| `vision.blocks.5.norm1.weight` | BF16 | `[1024]` | `[866484224,866486272]` | 2048 | 2048 |
| `vision.blocks.5.norm2.weight` | BF16 | `[1024]` | `[866486272,866488320]` | 2048 | 2048 |
| `vision.blocks.6.attn.wo.bias` | BF16 | `[1024]` | `[866488320,866490368]` | 2048 | 2048 |
| `vision.blocks.6.attn.wo.weight` | BF16 | `[1024,1024]` | `[866490368,868587520]` | 2097152 | 2097152 |
| `vision.blocks.6.attn.wqkv.bias` | BF16 | `[3072]` | `[868587520,868593664]` | 6144 | 6144 |
| `vision.blocks.6.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[868593664,874885120]` | 6291456 | 6291456 |
| `vision.blocks.6.mlp.w1.weight` | BF16 | `[5632,1024]` | `[874885120,886419456]` | 11534336 | 11534336 |
| `vision.blocks.6.mlp.w2.weight` | BF16 | `[1024,2816]` | `[886419456,892186624]` | 5767168 | 5767168 |
| `vision.blocks.6.norm1.weight` | BF16 | `[1024]` | `[892186624,892188672]` | 2048 | 2048 |
| `vision.blocks.6.norm2.weight` | BF16 | `[1024]` | `[892188672,892190720]` | 2048 | 2048 |
| `vision.blocks.7.attn.wo.bias` | BF16 | `[1024]` | `[892190720,892192768]` | 2048 | 2048 |
| `vision.blocks.7.attn.wo.weight` | BF16 | `[1024,1024]` | `[892192768,894289920]` | 2097152 | 2097152 |
| `vision.blocks.7.attn.wqkv.bias` | BF16 | `[3072]` | `[894289920,894296064]` | 6144 | 6144 |
| `vision.blocks.7.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[894296064,900587520]` | 6291456 | 6291456 |
| `vision.blocks.7.mlp.w1.weight` | BF16 | `[5632,1024]` | `[900587520,912121856]` | 11534336 | 11534336 |
| `vision.blocks.7.mlp.w2.weight` | BF16 | `[1024,2816]` | `[912121856,917889024]` | 5767168 | 5767168 |
| `vision.blocks.7.norm1.weight` | BF16 | `[1024]` | `[917889024,917891072]` | 2048 | 2048 |
| `vision.blocks.7.norm2.weight` | BF16 | `[1024]` | `[917891072,917893120]` | 2048 | 2048 |
| `vision.blocks.8.attn.wo.bias` | BF16 | `[1024]` | `[917893120,917895168]` | 2048 | 2048 |
| `vision.blocks.8.attn.wo.weight` | BF16 | `[1024,1024]` | `[917895168,919992320]` | 2097152 | 2097152 |
| `vision.blocks.8.attn.wqkv.bias` | BF16 | `[3072]` | `[919992320,919998464]` | 6144 | 6144 |
| `vision.blocks.8.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[919998464,926289920]` | 6291456 | 6291456 |
| `vision.blocks.8.mlp.w1.weight` | BF16 | `[5632,1024]` | `[926289920,937824256]` | 11534336 | 11534336 |
| `vision.blocks.8.mlp.w2.weight` | BF16 | `[1024,2816]` | `[937824256,943591424]` | 5767168 | 5767168 |
| `vision.blocks.8.norm1.weight` | BF16 | `[1024]` | `[943591424,943593472]` | 2048 | 2048 |
| `vision.blocks.8.norm2.weight` | BF16 | `[1024]` | `[943593472,943595520]` | 2048 | 2048 |
| `vision.blocks.9.attn.wo.bias` | BF16 | `[1024]` | `[943595520,943597568]` | 2048 | 2048 |
| `vision.blocks.9.attn.wo.weight` | BF16 | `[1024,1024]` | `[943597568,945694720]` | 2097152 | 2097152 |
| `vision.blocks.9.attn.wqkv.bias` | BF16 | `[3072]` | `[945694720,945700864]` | 6144 | 6144 |
| `vision.blocks.9.attn.wqkv.weight` | BF16 | `[3072,1024]` | `[945700864,951992320]` | 6291456 | 6291456 |
| `vision.blocks.9.mlp.w1.weight` | BF16 | `[5632,1024]` | `[951992320,963526656]` | 11534336 | 11534336 |
| `vision.blocks.9.mlp.w2.weight` | BF16 | `[1024,2816]` | `[963526656,969293824]` | 5767168 | 5767168 |
| `vision.blocks.9.norm1.weight` | BF16 | `[1024]` | `[969293824,969295872]` | 2048 | 2048 |
| `vision.blocks.9.norm2.weight` | BF16 | `[1024]` | `[969295872,969297920]` | 2048 | 2048 |
| `vision.norm.weight` | BF16 | `[1024]` | `[969297920,969299968]` | 2048 | 2048 |
| `vision.patch_embed.proj.bias` | BF16 | `[1024]` | `[969299968,969302016]` | 2048 | 2048 |
| `vision.patch_embed.proj.weight` | BF16 | `[1024,588]` | `[969302016,970506240]` | 1204224 | 1204224 |
- 1214 file_size=148030088 (0.148030 GB)
- 1214 header_len N=640; 8+N=648
- 1214 tensor count in this shard header: 7
- 1214 sum of (data_offsets[1]-data_offsets[0])=148029440
- 1214 data_offsets min start=0 max end=148029440; file_size-(8+N+max_end)=0; file_size-max_end=648; min_start-(8+N)=-648
- 1214 tensors whose data_offsets length differs from dtype*numel: 0
- 1214 tensors in header order:
| tensor | dtype | shape | data_offsets | offset_bytes | dtype_numel_bytes |
| --- | --- | --- | --- | ---: | ---: |
| `aligner.w1.bias` | BF16 | `[5120]` | `[0,10240]` | 10240 | 10240 |
| `aligner.w1.weight` | BF16 | `[5120,9216]` | `[10240,94382080]` | 94371840 | 94371840 |
| `aligner.w2.bias` | BF16 | `[5120]` | `[94382080,94392320]` | 10240 | 10240 |
| `aligner.w2.weight` | BF16 | `[5120,5120]` | `[94392320,146821120]` | 52428800 | 52428800 |
| `vision.norm.weight` | BF16 | `[1024]` | `[146821120,146823168]` | 2048 | 2048 |
| `vision.patch_embed.proj.bias` | BF16 | `[1024]` | `[146823168,146825216]` | 2048 | 2048 |
| `vision.patch_embed.proj.weight` | BF16 | `[1024,588]` | `[146825216,148029440]` | 1204224 | 1204224 |
### Where 1017 shard-1 tensors are stored in 1214
| 1214 location | tensor count |
| --- | ---: |
| `model-00001-of-00048.safetensors` | 7 |
| `model-00003-of-00048.safetensors` | 8 |
| `model-00004-of-00048.safetensors` | 8 |
| `model-00005-of-00048.safetensors` | 8 |
| `model-00006-of-00048.safetensors` | 8 |
| `model-00007-of-00048.safetensors` | 8 |
| `model-00008-of-00048.safetensors` | 8 |
| `model-00009-of-00048.safetensors` | 8 |
| `model-00010-of-00048.safetensors` | 8 |
| `model-00011-of-00048.safetensors` | 8 |
| `model-00012-of-00048.safetensors` | 8 |
| `model-00013-of-00048.safetensors` | 8 |
| `model-00014-of-00048.safetensors` | 8 |
| `model-00015-of-00048.safetensors` | 8 |
| `model-00016-of-00048.safetensors` | 8 |
| `model-00017-of-00048.safetensors` | 8 |
| `model-00018-of-00048.safetensors` | 8 |
| `model-00019-of-00048.safetensors` | 8 |
| `model-00020-of-00048.safetensors` | 8 |
| `model-00021-of-00048.safetensors` | 8 |
| `model-00022-of-00048.safetensors` | 8 |
| `model-00023-of-00048.safetensors` | 8 |
| `model-00024-of-00048.safetensors` | 8 |
| `model-00025-of-00048.safetensors` | 8 |
| `model-00026-of-00048.safetensors` | 8 |
| `model-00027-of-00048.safetensors` | 8 |
| `model-00028-of-00048.safetensors` | 8 |
| `model-00029-of-00048.safetensors` | 8 |
| `model-00030-of-00048.safetensors` | 8 |
| `model-00031-of-00048.safetensors` | 8 |
| `model-00032-of-00048.safetensors` | 8 |
| `model-00033-of-00048.safetensors` | 8 |
| `model-00034-of-00048.safetensors` | 8 |
| tensor | 1017 dtype | 1017 shape | 1017 offset_bytes | 1214 index shard | 1214 header shard | 1214 dtype | 1214 shape | 1214 offset_bytes |
| --- | --- | --- | ---: | --- | --- | --- | --- | ---: |
| `aligner.w1.bias` | BF16 | `[5120]` | 10240 | `model-00001-of-00048.safetensors` | `model-00001-of-00048.safetensors` | BF16 | `[5120]` | 10240 |
| `aligner.w1.weight` | BF16 | `[5120,9216]` | 94371840 | `model-00001-of-00048.safetensors` | `model-00001-of-00048.safetensors` | BF16 | `[5120,9216]` | 94371840 |
| `aligner.w2.bias` | BF16 | `[5120]` | 10240 | `model-00001-of-00048.safetensors` | `model-00001-of-00048.safetensors` | BF16 | `[5120]` | 10240 |
| `aligner.w2.weight` | BF16 | `[5120,5120]` | 52428800 | `model-00001-of-00048.safetensors` | `model-00001-of-00048.safetensors` | BF16 | `[5120,5120]` | 52428800 |
| `vision.blocks.0.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00003-of-00048.safetensors` | `model-00003-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.0.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00003-of-00048.safetensors` | `model-00003-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.0.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00003-of-00048.safetensors` | `model-00003-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.0.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00003-of-00048.safetensors` | `model-00003-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.0.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00003-of-00048.safetensors` | `model-00003-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.0.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00003-of-00048.safetensors` | `model-00003-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.0.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00003-of-00048.safetensors` | `model-00003-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.0.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00003-of-00048.safetensors` | `model-00003-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.1.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00004-of-00048.safetensors` | `model-00004-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.1.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00004-of-00048.safetensors` | `model-00004-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.1.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00004-of-00048.safetensors` | `model-00004-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.1.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00004-of-00048.safetensors` | `model-00004-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.1.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00004-of-00048.safetensors` | `model-00004-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.1.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00004-of-00048.safetensors` | `model-00004-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.1.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00004-of-00048.safetensors` | `model-00004-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.1.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00004-of-00048.safetensors` | `model-00004-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.10.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00013-of-00048.safetensors` | `model-00013-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.10.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00013-of-00048.safetensors` | `model-00013-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.10.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00013-of-00048.safetensors` | `model-00013-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.10.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00013-of-00048.safetensors` | `model-00013-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.10.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00013-of-00048.safetensors` | `model-00013-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.10.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00013-of-00048.safetensors` | `model-00013-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.10.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00013-of-00048.safetensors` | `model-00013-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.10.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00013-of-00048.safetensors` | `model-00013-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.11.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00014-of-00048.safetensors` | `model-00014-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.11.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00014-of-00048.safetensors` | `model-00014-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.11.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00014-of-00048.safetensors` | `model-00014-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.11.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00014-of-00048.safetensors` | `model-00014-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.11.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00014-of-00048.safetensors` | `model-00014-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.11.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00014-of-00048.safetensors` | `model-00014-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.11.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00014-of-00048.safetensors` | `model-00014-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.11.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00014-of-00048.safetensors` | `model-00014-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.12.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00015-of-00048.safetensors` | `model-00015-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.12.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00015-of-00048.safetensors` | `model-00015-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.12.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00015-of-00048.safetensors` | `model-00015-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.12.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00015-of-00048.safetensors` | `model-00015-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.12.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00015-of-00048.safetensors` | `model-00015-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.12.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00015-of-00048.safetensors` | `model-00015-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.12.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00015-of-00048.safetensors` | `model-00015-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.12.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00015-of-00048.safetensors` | `model-00015-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.13.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00016-of-00048.safetensors` | `model-00016-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.13.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00016-of-00048.safetensors` | `model-00016-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.13.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00016-of-00048.safetensors` | `model-00016-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.13.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00016-of-00048.safetensors` | `model-00016-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.13.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00016-of-00048.safetensors` | `model-00016-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.13.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00016-of-00048.safetensors` | `model-00016-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.13.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00016-of-00048.safetensors` | `model-00016-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.13.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00016-of-00048.safetensors` | `model-00016-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.14.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00017-of-00048.safetensors` | `model-00017-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.14.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00017-of-00048.safetensors` | `model-00017-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.14.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00017-of-00048.safetensors` | `model-00017-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.14.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00017-of-00048.safetensors` | `model-00017-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.14.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00017-of-00048.safetensors` | `model-00017-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.14.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00017-of-00048.safetensors` | `model-00017-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.14.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00017-of-00048.safetensors` | `model-00017-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.14.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00017-of-00048.safetensors` | `model-00017-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.15.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00018-of-00048.safetensors` | `model-00018-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.15.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00018-of-00048.safetensors` | `model-00018-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.15.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00018-of-00048.safetensors` | `model-00018-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.15.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00018-of-00048.safetensors` | `model-00018-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.15.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00018-of-00048.safetensors` | `model-00018-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.15.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00018-of-00048.safetensors` | `model-00018-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.15.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00018-of-00048.safetensors` | `model-00018-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.15.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00018-of-00048.safetensors` | `model-00018-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.16.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00019-of-00048.safetensors` | `model-00019-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.16.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00019-of-00048.safetensors` | `model-00019-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.16.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00019-of-00048.safetensors` | `model-00019-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.16.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00019-of-00048.safetensors` | `model-00019-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.16.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00019-of-00048.safetensors` | `model-00019-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.16.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00019-of-00048.safetensors` | `model-00019-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.16.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00019-of-00048.safetensors` | `model-00019-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.16.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00019-of-00048.safetensors` | `model-00019-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.17.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00020-of-00048.safetensors` | `model-00020-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.17.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00020-of-00048.safetensors` | `model-00020-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.17.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00020-of-00048.safetensors` | `model-00020-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.17.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00020-of-00048.safetensors` | `model-00020-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.17.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00020-of-00048.safetensors` | `model-00020-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.17.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00020-of-00048.safetensors` | `model-00020-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.17.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00020-of-00048.safetensors` | `model-00020-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.17.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00020-of-00048.safetensors` | `model-00020-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.18.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00021-of-00048.safetensors` | `model-00021-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.18.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00021-of-00048.safetensors` | `model-00021-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.18.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00021-of-00048.safetensors` | `model-00021-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.18.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00021-of-00048.safetensors` | `model-00021-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.18.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00021-of-00048.safetensors` | `model-00021-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.18.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00021-of-00048.safetensors` | `model-00021-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.18.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00021-of-00048.safetensors` | `model-00021-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.18.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00021-of-00048.safetensors` | `model-00021-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.19.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00022-of-00048.safetensors` | `model-00022-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.19.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00022-of-00048.safetensors` | `model-00022-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.19.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00022-of-00048.safetensors` | `model-00022-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.19.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00022-of-00048.safetensors` | `model-00022-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.19.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00022-of-00048.safetensors` | `model-00022-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.19.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00022-of-00048.safetensors` | `model-00022-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.19.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00022-of-00048.safetensors` | `model-00022-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.19.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00022-of-00048.safetensors` | `model-00022-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.2.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00005-of-00048.safetensors` | `model-00005-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.2.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00005-of-00048.safetensors` | `model-00005-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.2.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00005-of-00048.safetensors` | `model-00005-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.2.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00005-of-00048.safetensors` | `model-00005-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.2.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00005-of-00048.safetensors` | `model-00005-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.2.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00005-of-00048.safetensors` | `model-00005-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.2.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00005-of-00048.safetensors` | `model-00005-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.2.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00005-of-00048.safetensors` | `model-00005-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.20.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00023-of-00048.safetensors` | `model-00023-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.20.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00023-of-00048.safetensors` | `model-00023-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.20.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00023-of-00048.safetensors` | `model-00023-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.20.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00023-of-00048.safetensors` | `model-00023-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.20.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00023-of-00048.safetensors` | `model-00023-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.20.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00023-of-00048.safetensors` | `model-00023-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.20.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00023-of-00048.safetensors` | `model-00023-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.20.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00023-of-00048.safetensors` | `model-00023-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.21.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00024-of-00048.safetensors` | `model-00024-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.21.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00024-of-00048.safetensors` | `model-00024-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.21.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00024-of-00048.safetensors` | `model-00024-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.21.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00024-of-00048.safetensors` | `model-00024-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.21.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00024-of-00048.safetensors` | `model-00024-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.21.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00024-of-00048.safetensors` | `model-00024-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.21.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00024-of-00048.safetensors` | `model-00024-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.21.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00024-of-00048.safetensors` | `model-00024-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.22.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00025-of-00048.safetensors` | `model-00025-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.22.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00025-of-00048.safetensors` | `model-00025-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.22.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00025-of-00048.safetensors` | `model-00025-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.22.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00025-of-00048.safetensors` | `model-00025-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.22.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00025-of-00048.safetensors` | `model-00025-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.22.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00025-of-00048.safetensors` | `model-00025-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.22.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00025-of-00048.safetensors` | `model-00025-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.22.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00025-of-00048.safetensors` | `model-00025-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.23.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00026-of-00048.safetensors` | `model-00026-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.23.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00026-of-00048.safetensors` | `model-00026-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.23.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00026-of-00048.safetensors` | `model-00026-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.23.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00026-of-00048.safetensors` | `model-00026-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.23.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00026-of-00048.safetensors` | `model-00026-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.23.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00026-of-00048.safetensors` | `model-00026-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.23.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00026-of-00048.safetensors` | `model-00026-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.23.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00026-of-00048.safetensors` | `model-00026-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.24.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00027-of-00048.safetensors` | `model-00027-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.24.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00027-of-00048.safetensors` | `model-00027-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.24.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00027-of-00048.safetensors` | `model-00027-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.24.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00027-of-00048.safetensors` | `model-00027-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.24.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00027-of-00048.safetensors` | `model-00027-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.24.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00027-of-00048.safetensors` | `model-00027-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.24.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00027-of-00048.safetensors` | `model-00027-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.24.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00027-of-00048.safetensors` | `model-00027-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.25.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00028-of-00048.safetensors` | `model-00028-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.25.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00028-of-00048.safetensors` | `model-00028-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.25.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00028-of-00048.safetensors` | `model-00028-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.25.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00028-of-00048.safetensors` | `model-00028-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.25.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00028-of-00048.safetensors` | `model-00028-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.25.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00028-of-00048.safetensors` | `model-00028-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.25.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00028-of-00048.safetensors` | `model-00028-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.25.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00028-of-00048.safetensors` | `model-00028-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.26.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00029-of-00048.safetensors` | `model-00029-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.26.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00029-of-00048.safetensors` | `model-00029-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.26.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00029-of-00048.safetensors` | `model-00029-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.26.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00029-of-00048.safetensors` | `model-00029-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.26.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00029-of-00048.safetensors` | `model-00029-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.26.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00029-of-00048.safetensors` | `model-00029-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.26.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00029-of-00048.safetensors` | `model-00029-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.26.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00029-of-00048.safetensors` | `model-00029-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.27.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00030-of-00048.safetensors` | `model-00030-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.27.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00030-of-00048.safetensors` | `model-00030-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.27.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00030-of-00048.safetensors` | `model-00030-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.27.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00030-of-00048.safetensors` | `model-00030-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.27.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00030-of-00048.safetensors` | `model-00030-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.27.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00030-of-00048.safetensors` | `model-00030-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.27.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00030-of-00048.safetensors` | `model-00030-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.27.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00030-of-00048.safetensors` | `model-00030-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.28.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00031-of-00048.safetensors` | `model-00031-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.28.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00031-of-00048.safetensors` | `model-00031-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.28.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00031-of-00048.safetensors` | `model-00031-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.28.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00031-of-00048.safetensors` | `model-00031-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.28.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00031-of-00048.safetensors` | `model-00031-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.28.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00031-of-00048.safetensors` | `model-00031-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.28.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00031-of-00048.safetensors` | `model-00031-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.28.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00031-of-00048.safetensors` | `model-00031-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.29.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00032-of-00048.safetensors` | `model-00032-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.29.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00032-of-00048.safetensors` | `model-00032-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.29.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00032-of-00048.safetensors` | `model-00032-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.29.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00032-of-00048.safetensors` | `model-00032-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.29.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00032-of-00048.safetensors` | `model-00032-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.29.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00032-of-00048.safetensors` | `model-00032-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.29.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00032-of-00048.safetensors` | `model-00032-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.29.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00032-of-00048.safetensors` | `model-00032-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.3.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00006-of-00048.safetensors` | `model-00006-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.3.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00006-of-00048.safetensors` | `model-00006-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.3.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00006-of-00048.safetensors` | `model-00006-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.3.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00006-of-00048.safetensors` | `model-00006-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.3.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00006-of-00048.safetensors` | `model-00006-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.3.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00006-of-00048.safetensors` | `model-00006-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.3.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00006-of-00048.safetensors` | `model-00006-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.3.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00006-of-00048.safetensors` | `model-00006-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.30.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00033-of-00048.safetensors` | `model-00033-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.30.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00033-of-00048.safetensors` | `model-00033-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.30.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00033-of-00048.safetensors` | `model-00033-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.30.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00033-of-00048.safetensors` | `model-00033-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.30.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00033-of-00048.safetensors` | `model-00033-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.30.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00033-of-00048.safetensors` | `model-00033-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.30.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00033-of-00048.safetensors` | `model-00033-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.30.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00033-of-00048.safetensors` | `model-00033-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.31.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00034-of-00048.safetensors` | `model-00034-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.31.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00034-of-00048.safetensors` | `model-00034-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.31.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00034-of-00048.safetensors` | `model-00034-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.31.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00034-of-00048.safetensors` | `model-00034-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.31.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00034-of-00048.safetensors` | `model-00034-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.31.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00034-of-00048.safetensors` | `model-00034-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.31.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00034-of-00048.safetensors` | `model-00034-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.31.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00034-of-00048.safetensors` | `model-00034-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.4.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00007-of-00048.safetensors` | `model-00007-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.4.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00007-of-00048.safetensors` | `model-00007-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.4.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00007-of-00048.safetensors` | `model-00007-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.4.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00007-of-00048.safetensors` | `model-00007-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.4.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00007-of-00048.safetensors` | `model-00007-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.4.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00007-of-00048.safetensors` | `model-00007-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.4.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00007-of-00048.safetensors` | `model-00007-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.4.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00007-of-00048.safetensors` | `model-00007-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.5.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00008-of-00048.safetensors` | `model-00008-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.5.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00008-of-00048.safetensors` | `model-00008-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.5.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00008-of-00048.safetensors` | `model-00008-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.5.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00008-of-00048.safetensors` | `model-00008-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.5.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00008-of-00048.safetensors` | `model-00008-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.5.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00008-of-00048.safetensors` | `model-00008-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.5.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00008-of-00048.safetensors` | `model-00008-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.5.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00008-of-00048.safetensors` | `model-00008-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.6.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00009-of-00048.safetensors` | `model-00009-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.6.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00009-of-00048.safetensors` | `model-00009-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.6.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00009-of-00048.safetensors` | `model-00009-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.6.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00009-of-00048.safetensors` | `model-00009-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.6.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00009-of-00048.safetensors` | `model-00009-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.6.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00009-of-00048.safetensors` | `model-00009-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.6.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00009-of-00048.safetensors` | `model-00009-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.6.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00009-of-00048.safetensors` | `model-00009-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.7.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00010-of-00048.safetensors` | `model-00010-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.7.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00010-of-00048.safetensors` | `model-00010-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.7.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00010-of-00048.safetensors` | `model-00010-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.7.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00010-of-00048.safetensors` | `model-00010-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.7.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00010-of-00048.safetensors` | `model-00010-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.7.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00010-of-00048.safetensors` | `model-00010-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.7.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00010-of-00048.safetensors` | `model-00010-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.7.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00010-of-00048.safetensors` | `model-00010-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.8.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00011-of-00048.safetensors` | `model-00011-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.8.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00011-of-00048.safetensors` | `model-00011-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.8.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00011-of-00048.safetensors` | `model-00011-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.8.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00011-of-00048.safetensors` | `model-00011-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.8.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00011-of-00048.safetensors` | `model-00011-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.8.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00011-of-00048.safetensors` | `model-00011-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.8.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00011-of-00048.safetensors` | `model-00011-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.8.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00011-of-00048.safetensors` | `model-00011-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.9.attn.wo.bias` | BF16 | `[1024]` | 2048 | `model-00012-of-00048.safetensors` | `model-00012-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.9.attn.wo.weight` | BF16 | `[1024,1024]` | 2097152 | `model-00012-of-00048.safetensors` | `model-00012-of-00048.safetensors` | BF16 | `[1024,1024]` | 2097152 |
| `vision.blocks.9.attn.wqkv.bias` | BF16 | `[3072]` | 6144 | `model-00012-of-00048.safetensors` | `model-00012-of-00048.safetensors` | BF16 | `[3072]` | 6144 |
| `vision.blocks.9.attn.wqkv.weight` | BF16 | `[3072,1024]` | 6291456 | `model-00012-of-00048.safetensors` | `model-00012-of-00048.safetensors` | BF16 | `[3072,1024]` | 6291456 |
| `vision.blocks.9.mlp.w1.weight` | BF16 | `[5632,1024]` | 11534336 | `model-00012-of-00048.safetensors` | `model-00012-of-00048.safetensors` | BF16 | `[5632,1024]` | 11534336 |
| `vision.blocks.9.mlp.w2.weight` | BF16 | `[1024,2816]` | 5767168 | `model-00012-of-00048.safetensors` | `model-00012-of-00048.safetensors` | BF16 | `[1024,2816]` | 5767168 |
| `vision.blocks.9.norm1.weight` | BF16 | `[1024]` | 2048 | `model-00012-of-00048.safetensors` | `model-00012-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.blocks.9.norm2.weight` | BF16 | `[1024]` | 2048 | `model-00012-of-00048.safetensors` | `model-00012-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.norm.weight` | BF16 | `[1024]` | 2048 | `model-00001-of-00048.safetensors` | `model-00001-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.patch_embed.proj.bias` | BF16 | `[1024]` | 2048 | `model-00001-of-00048.safetensors` | `model-00001-of-00048.safetensors` | BF16 | `[1024]` | 2048 |
| `vision.patch_embed.proj.weight` | BF16 | `[1024,588]` | 1204224 | `model-00001-of-00048.safetensors` | `model-00001-of-00048.safetensors` | BF16 | `[1024,588]` | 1204224 |

## 5. Engram
### Fields whose key or string value contains `engram`
#### `inference/config.json`
- `$.engram_compressed_vocab_size`: equal
  - 1017 = 99092
  - 1214 = 99092
- `$.engram_head_dim`: equal
  - 1017 = 256
  - 1214 = 256
- `$.engram_layer_ids`: equal
  - 1017:
```json
[
  1,
  14
]
```
  - 1214:
```json
[
  1,
  14
]
```
- `$.engram_max_ngram_size`: equal
  - 1017 = 4
  - 1214 = 4
- `$.engram_n_heads`: equal
  - 1017 = 8
  - 1214 = 8
- `$.engram_num_embeddings`: equal
  - 1017:
```json
[
  384006168,
  384016682
]
```
  - 1214:
```json
[
  384006168,
  384016682
]
```
- `$.engram_pad_id`: equal
  - 1017 = 2
  - 1214 = 2
- `$.engram_vocab_size`: equal
  - 1017 = 16000000
  - 1214 = 16000000
#### `config.json`
- `$.text_config.engram_compressed_vocab_size`: equal
  - 1017 = 99092
  - 1214 = 99092
- `$.text_config.engram_head_dim`: equal
  - 1017 = 256
  - 1214 = 256
- `$.text_config.engram_layer_ids`: equal
  - 1017:
```json
[
  1,
  14
]
```
  - 1214:
```json
[
  1,
  14
]
```
- `$.text_config.engram_max_ngram_size`: equal
  - 1017 = 4
  - 1214 = 4
- `$.text_config.engram_n_heads`: equal
  - 1017 = 8
  - 1214 = 8
- `$.text_config.engram_num_embeddings`: equal
  - 1017:
```json
[
  384006168,
  384016682
]
```
  - 1214:
```json
[
  384006168,
  384016682
]
```
- `$.text_config.engram_pad_token_id`: equal
  - 1017 = 2
  - 1214 = 2
- `$.text_config.engram_vocab_size`: equal
  - 1017 = 16000000
  - 1214 = 16000000
### inference/engram.py
- raw bytes equal: True
- logical lines: 1017=184 1214=184
- unified diff added lines=0 removed lines=0 total diff lines=0
(no logical-line differences)
### inference/model.py Engram blocks
- inference/model.py raw bytes equal: True
- inference/model.py text equal: True
- 1017 blocks whose name contains `engram`: ['class ParallelEngramEmbedding lines 296-325', 'class Engram lines 328-365']
- 1214 blocks whose name contains `engram`: ['class ParallelEngramEmbedding lines 296-325', 'class Engram lines 328-365']
#### `Engram` 1017 lines 328-365 vs 1214 lines 328-365
- block text equal: True
#### `ParallelEngramEmbedding` 1017 lines 296-325 vs 1214 lines 296-325
- block text equal: True
### Lines in inference/model.py containing `engram` (case-insensitive)
- 1017 count=29
  - L10: from engram import EngramLayout, NgramHashState
  - L48:     values (norm_eps, score_func, hc_*, engram_*) do match it."""
  - L106:     # engram: n-gram hash lookups added into the residual stream at a few layers
  - L107:     engram_layer_ids: tuple[int, ...] = ()
  - L108:     engram_num_embeddings: tuple[int, ...] = ()  # unpadded table rows; each rank allocates ceil(rows / world_size)
  - L109:     engram_max_ngram_size: int = 1
  - L110:     engram_vocab_size: int = 0  # bucket size each (n-gram size, head) starts searching primes from
  - L111:     engram_n_heads: int = 0
  - L112:     engram_head_dim: int = 0
  - L113:     engram_pad_id: int = 2  # token that fills n-gram slots with no history; matches training
  - L115:     engram_compressed_vocab_size: int = 0
  - L296: class ParallelEngramEmbedding(nn.Module):
  - L328: class Engram(nn.Module):
  - L335:     def __init__(self, args: ModelArgs, layer_id: int, layout: EngramLayout):
  - L343:         self.embed = ParallelEngramEmbedding(layout.num_embeddings[self.layer_hash_index], layout.head_dim)
  - L925:         engram_layout: EngramLayout | None = None,
  - L932:         self.engram = None
  - L933:         if engram_layout is not None and layer_id in engram_layout.layer_ids:
  - L934:             self.engram = Engram(args, layer_id, engram_layout)
  - L1188:     this sets the globals at the top of the file. The tokenizer only feeds the engram token map."""
  - L1200:         self.engram_layout = EngramLayout.from_args(args)
  - L1201:         self.engram_hash = (
  - L1202:             NgramHashState(args, self.engram_layout, tokenizer) if self.engram_layout is not None else None
  - L1207:             self.layers.append(Block(layer_id, args, self.engram_layout))
  - L1253:         # image tokens take no part in an n-gram and get no engram contribution; text-only needs no mask
  - L1254:         engram_mask = None if image_mask is None else ~image_mask
  - L1255:         engram_hashes = self.engram_hash(input_ids, start_pos, engram_mask) if self.engram_hash is not None else None
  - L1265:             if layer.engram is not None:
  - L1266:                 h = layer.engram(h, engram_hashes[:, :, layer.engram.layer_hash_index, :], engram_mask)
- 1214 count=29
  - L10: from engram import EngramLayout, NgramHashState
  - L48:     values (norm_eps, score_func, hc_*, engram_*) do match it."""
  - L106:     # engram: n-gram hash lookups added into the residual stream at a few layers
  - L107:     engram_layer_ids: tuple[int, ...] = ()
  - L108:     engram_num_embeddings: tuple[int, ...] = ()  # unpadded table rows; each rank allocates ceil(rows / world_size)
  - L109:     engram_max_ngram_size: int = 1
  - L110:     engram_vocab_size: int = 0  # bucket size each (n-gram size, head) starts searching primes from
  - L111:     engram_n_heads: int = 0
  - L112:     engram_head_dim: int = 0
  - L113:     engram_pad_id: int = 2  # token that fills n-gram slots with no history; matches training
  - L115:     engram_compressed_vocab_size: int = 0
  - L296: class ParallelEngramEmbedding(nn.Module):
  - L328: class Engram(nn.Module):
  - L335:     def __init__(self, args: ModelArgs, layer_id: int, layout: EngramLayout):
  - L343:         self.embed = ParallelEngramEmbedding(layout.num_embeddings[self.layer_hash_index], layout.head_dim)
  - L925:         engram_layout: EngramLayout | None = None,
  - L932:         self.engram = None
  - L933:         if engram_layout is not None and layer_id in engram_layout.layer_ids:
  - L934:             self.engram = Engram(args, layer_id, engram_layout)
  - L1188:     this sets the globals at the top of the file. The tokenizer only feeds the engram token map."""
  - L1200:         self.engram_layout = EngramLayout.from_args(args)
  - L1201:         self.engram_hash = (
  - L1202:             NgramHashState(args, self.engram_layout, tokenizer) if self.engram_layout is not None else None
  - L1207:             self.layers.append(Block(layer_id, args, self.engram_layout))
  - L1253:         # image tokens take no part in an n-gram and get no engram contribution; text-only needs no mask
  - L1254:         engram_mask = None if image_mask is None else ~image_mask
  - L1255:         engram_hashes = self.engram_hash(input_ids, start_pos, engram_mask) if self.engram_hash is not None else None
  - L1265:             if layer.engram is not None:
  - L1266:                 h = layer.engram(h, engram_hashes[:, :, layer.engram.layer_hash_index, :], engram_mask)

## Fetch failures
- none

Generated by `pov/weights/s1_diff.py`.
