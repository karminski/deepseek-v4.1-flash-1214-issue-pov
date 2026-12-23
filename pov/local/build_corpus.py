"""Build the conversation corpus for R9/R10 (router statistics and bias-patch evaluation).

Clean model replies from the L2 API runs (several prompt types, no visible derail), the experiment Z replies
(known collapse points), and hand-written conversations covering Chinese, code/JSON, markdown documents with
new sections, and multi-turn chats. Output: pov/local/corpus.json
"""

import json
import pathlib
import re

from pov.scan import REPLIES
from pov.very import CJK_RE

ROOT = pathlib.Path(__file__).resolve().parents[2]
JUNK = re.compile(r"[A-Za-z][#<$`|\\{}\[\]~^]|<\||<｜|<tool_call>|<ds")
MAX_CHARS = 1100


def clean(text: str, user: str) -> bool:
    if not text or JUNK.search(text[:MAX_CHARS]):
        return False
    return bool(CJK_RE.search(user)) == bool(CJK_RE.search(text[:MAX_CHARS]))


def api_replies(per_user: int = 2) -> list[dict]:
    out, seen = [], {}
    for path in sorted((ROOT / "results").glob("raw_L2_part1_*_20261216-004009.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("error") or r.get("arm") not in ("B_tool_weather", "D_sys_len"):
                continue
            text, user = r.get("content") or "", r["user"]
            if seen.get(user, 0) >= per_user or not clean(text, user):
                continue
            seen[user] = seen.get(user, 0) + 1
            out.append({"name": f"api|{user}|{seen[user]}", "messages": [
                {"role": "user", "content": user}, {"role": "assistant", "content": text[:MAX_CHARS]}]})
    return out


HANDWRITTEN = [
    ("zh_greeting", [("user", "你好"), ("assistant", "你好！很高兴见到你。请问今天有什么可以帮你的吗？无论是学习、工作还是生活上的问题，都可以随时问我。")]),
    ("zh_explain", [("user", "用通俗的话解释一下什么是哈希表"),
                    ("assistant", "哈希表就像一个带编号的储物柜。你把东西交给管理员，他会根据物品的名字算出一个柜子编号，"
                                  "然后把东西放进去。下次你报出名字，他用同样的方法算出编号，就能直接找到柜子，不用一个个翻。"
                                  "如果两个名字算出了同一个编号，就叫哈希冲突，常见的解决办法是在同一个柜子里挂一个小链表，或者换下一个空柜子。")]),
    ("code_json", [("user", "Give me a JSON example of a user profile and a Python function that loads it."),
                   ("assistant", "Here is an example profile:\n\n```json\n{\n  \"name\": \"Alice\",\n  \"age\": 30,\n"
                                 "  \"bio\": \"If you can read this, the file loaded correctly.\",\n  \"tags\": [\"admin\", \"beta\"]\n}\n```\n\n"
                                 "And a loader:\n\n```python\nimport json\n\n\ndef load_profile(path: str) -> dict:\n"
                                 "    \"\"\"How can we be sure the file exists? Let open() raise if it does not.\"\"\"\n"
                                 "    with open(path, encoding=\"utf-8\") as f:\n        return json.load(f)\n```\n\n"
                                 "You can call `load_profile(\"profile.json\")` and access fields like `profile[\"name\"]`.")]),
    ("markdown_doc", [("user", "Write a short project README with sections."),
                      ("assistant", "# Weather CLI\n\nA tiny command-line tool that prints the current weather.\n\n"
                                    "## Installation\n\nInstall it with pip:\n\n    pip install weather-cli\n\n"
                                    "## Usage\n\nRun `weather Paris` to see the forecast. If you need hourly data, add `--hourly`.\n\n"
                                    "## Configuration\n\nSet the `WEATHER_API_KEY` environment variable before the first run.\n\n"
                                    "## License\n\nMIT. See the LICENSE file for details.")]),
    ("multi_turn", [("user", "Hi"), ("assistant", "Hello! What would you like to talk about today?"),
                    ("user", "Can you recommend a book?"),
                    ("assistant", "Sure! If you enjoy science fiction, try The Left Hand of Darkness by Ursula K. Le Guin. "
                                  "It explores gender and politics on an icy planet."),
                    ("user", "Thanks! Anything shorter?"),
                    ("assistant", "You're welcome! For something shorter, Ted Chiang's Story of Your Life is a novella "
                                  "you can finish in an evening. How do you feel about short stories in general?")]),
    ("long_prose", [("user", "Tell me about the history of tea in about 200 words."),
                    ("assistant", "Tea began in southwest China, where people chewed and brewed wild leaves thousands of years ago. "
                                  "By the Tang dynasty it had become a national habit, and Lu Yu wrote The Classic of Tea, "
                                  "the first book devoted to it. Monks carried tea to Japan, where it grew into an elaborate "
                                  "ceremony. In the seventeenth century Dutch and Portuguese traders brought it to Europe, and "
                                  "Britain soon developed a fierce appetite for it. To break China's monopoly, the British "
                                  "planted tea in India and Sri Lanka, which remain major producers today. Tea also shaped "
                                  "politics: taxes on it helped spark the American Revolution. Today it is the most widely "
                                  "consumed drink after water, enjoyed as green, black, oolong, white, and herbal infusions "
                                  "around the world.")]),
]


def main():
    items = [{"name": f"z|{u}|{i}", "messages": [{"role": "user", "content": u}, {"role": "assistant", "content": r}]}
             for i, (u, r) in enumerate(REPLIES)]
    items += api_replies()
    items += [{"name": f"hand|{n}", "messages": [{"role": r, "content": c} for r, c in msgs]} for n, msgs in HANDWRITTEN]
    out = pathlib.Path(__file__).with_name("corpus.json")
    out.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(items)} conversations -> {out}")
    for it in items:
        print(" ", it["name"], len(it["messages"][-1]["content"]))


if __name__ == "__main__":
    main()
