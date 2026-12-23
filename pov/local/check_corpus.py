"""Token lengths of the corpus and a decode smoke test (no model weights needed)."""

import json
import pathlib

from pov.weights.s2_hash import Hasher

h = Hasher(pathlib.Path("weights/official"), "1214")
corpus = json.loads(pathlib.Path(__file__).with_name("corpus.json").read_text(encoding="utf-8"))
lens = [len(h.ids(item["messages"], "chat")) for item in corpus]
ids = h.ids(corpus[0]["messages"], "chat")
print(len(corpus), "items, max tokens", max(lens))
print(repr(h.tok.backend_tokenizer.decode(ids[:8], skip_special_tokens=False)))
