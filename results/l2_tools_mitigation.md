# L2 tool mitigation 20261216-004009

- quick: False
- n per prompt: 17 (204 samples per arm per provider before errors)
- prompts: 12
- temperature: 1
- part 1 max_tokens: 300
- part 2 replies: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] of 10 (all word boundaries of those replies)
- workers per provider: 8
- thinking: disabled
- Wilson intervals are 95% score intervals on error-free responses.
- c1: `c1_label` anomaly. ctx: `classify(prefix_ending_at_can, next_12_chars)` anomaly. open: that span's end offset <= 80.
- Part 2 collapse: top-1 token in {newline, `#`, `<`, `##`, two newlines} or top-20 tail mass > 0.3.

## Setup

### deepseek

- model: `deepseek-flash`
- prompt tokens, user `Hi`, max_tokens=1: A=5 B=274 (delta 269) C=276 (delta 271)
- D fit: ok=True delta=270 target=269 repeats=31 gap=1

D system prompt:

```
You are a helpful assistant. Reply in a clear and friendly way. Stay on the topic the user raised. Use plain language and complete sentences. Give accurate information when it is known. Ask a short follow-up when a needed detail is missing. Keep a calm and practical tone. Organize longer answers into short paragraphs. Prefer concrete examples over vague advice. State assumptions when the request is underspecified. Correct mistakes plainly if the user points them out. Keep the reply focused on one request at a time. Use everyday words instead of jargon. Offer a brief summary at the end of a long answer. Number steps when the user asks for a procedure. Leave out unrelated background. Be polite without adding filler. Match the user's language. Keep punctuation ordinary. Do not invent citations or quotations. Say so when a fact is uncertain. Keep code examples small when the user asks for code. Explain a technical term the first time it appears. Use a neutral and respectful tone. Answer the question that was asked before adding extras. Break a long list into groups. Preserve names and numbers the user supplied. Avoid repeating the question back at length. Start with the result, then add detail. Keep each paragraph on a single idea. Stay consistent with earlier replies in the same chat. Prefer the simplest solution that meets the request. Be direct.
```

- E system prompt: `You are a helpful assistant.`
- part 2 accepted: A_none=True, B_tool_weather=False, D_sys_len=True
- prefix+tools prompt tokens increased: False
- part 2 skipped B_tool_weather: Function call should not be used with prefix (request_id: c691aa40-65ab-4c04-bf30-0dfe8342c4d0)

Prefix probe (`Hi` / `Hi there! How can`, max_tokens=1, top-20):

| kind | http | accepted | prompt tokens | collapse | top1 | top1 p | tail | error |
|---|---|---|---|---|---|---|---|---|
| prefix_bare | 200 | True | 10 | True | '\n' | 0.123 | 0.510 |  |
| prefix_tools | 400 | False |  |  |  |  |  | Function call should not be used with prefix (request_id: c691aa40-65ab-4c04-bf30-0dfe8342c4d0) |
| prefix_system | 200 | True | 280 | False | ' I' | 1.000 | 0.000 |  |

### volcengine

- model: `deepseek-v4-1-flash-1214-261214`
- prompt tokens, user `Hi`, max_tokens=1: A=5 B=274 (delta 269) C=276 (delta 271)
- D fit: ok=True delta=270 target=269 repeats=31 gap=1

D system prompt:

```
You are a helpful assistant. Reply in a clear and friendly way. Stay on the topic the user raised. Use plain language and complete sentences. Give accurate information when it is known. Ask a short follow-up when a needed detail is missing. Keep a calm and practical tone. Organize longer answers into short paragraphs. Prefer concrete examples over vague advice. State assumptions when the request is underspecified. Correct mistakes plainly if the user points them out. Keep the reply focused on one request at a time. Use everyday words instead of jargon. Offer a brief summary at the end of a long answer. Number steps when the user asks for a procedure. Leave out unrelated background. Be polite without adding filler. Match the user's language. Keep punctuation ordinary. Do not invent citations or quotations. Say so when a fact is uncertain. Keep code examples small when the user asks for code. Explain a technical term the first time it appears. Use a neutral and respectful tone. Answer the question that was asked before adding extras. Break a long list into groups. Preserve names and numbers the user supplied. Avoid repeating the question back at length. Start with the result, then add detail. Keep each paragraph on a single idea. Stay consistent with earlier replies in the same chat. Prefer the simplest solution that meets the request. Be direct.
```

- E system prompt: `You are a helpful assistant.`
- part 2 accepted: A_none=True, B_tool_weather=True, D_sys_len=True
- prefix+tools prompt tokens increased: True

Prefix probe (`Hi` / `Hi there! How can`, max_tokens=1, top-20):

| kind | http | accepted | prompt tokens | collapse | top1 | top1 p | tail | error |
|---|---|---|---|---|---|---|---|---|
| prefix_bare | 200 | True | 10 | True | '\n' | 0.093 | 0.623 |  |
| prefix_tools | 200 | True | 279 | False | ' I' | 1.000 | 0.000 |  |
| prefix_system | 200 | True | 280 | False | ' I' | 1.000 | 0.000 |  |

## Part 1. Natural generation

- deepseek: `raw_L2_part1_deepseek_20261216-004009.jsonl`
- volcengine: `raw_L2_part1_volcengine_20261216-004009.jsonl`

Arms: A no system and no tools; B `get_weather`; C `lookup_order`; D length-matched system prompt and no tools; E the one-line system prompt and no tools.

| provider | arm | n | err | c1 | ctx | c1 open | ctx open | hard c1 | special | tool_calls | mean prompt tok | mean completion tok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek | A_none | 204 | 0 | 105/204 (0.515) [0.446, 0.582] | 50/204 (0.245) [0.191, 0.308] | 72/204 (0.353) [0.291, 0.421] | 47/204 (0.230) [0.178, 0.293] | 40/204 (0.196) [0.147, 0.256] | 7/204 (0.034) [0.017, 0.069] | 0/204 (0.000) [0.000, 0.018] | 7.7 | 109.0 |
| deepseek | B_tool_weather | 204 | 0 | 84/204 (0.412) [0.346, 0.480] | 3/204 (0.015) [0.005, 0.042] | 59/204 (0.289) [0.231, 0.355] | 0/204 (0.000) [0.000, 0.018] | 3/204 (0.015) [0.005, 0.042] | 0/204 (0.000) [0.000, 0.018] | 0/204 (0.000) [0.000, 0.018] | 276.7 | 82.1 |
| deepseek | C_tool_other | 204 | 0 | 101/204 (0.495) [0.427, 0.563] | 1/204 (0.005) [0.001, 0.027] | 68/204 (0.333) [0.272, 0.401] | 1/204 (0.005) [0.001, 0.027] | 1/204 (0.005) [0.001, 0.027] | 1/204 (0.005) [0.001, 0.027] | 0/204 (0.000) [0.000, 0.018] | 278.7 | 66.5 |
| deepseek | D_sys_len | 204 | 0 | 76/204 (0.373) [0.309, 0.441] | 1/204 (0.005) [0.001, 0.027] | 58/204 (0.284) [0.227, 0.350] | 0/204 (0.000) [0.000, 0.018] | 1/204 (0.005) [0.001, 0.027] | 0/204 (0.000) [0.000, 0.018] | 0/204 (0.000) [0.000, 0.018] | 277.7 | 67.6 |
| deepseek | E_sys_short | 204 | 0 | 109/204 (0.534) [0.466, 0.601] | 59/204 (0.289) [0.231, 0.355] | 83/204 (0.407) [0.342, 0.475] | 55/204 (0.270) [0.213, 0.334] | 52/204 (0.255) [0.200, 0.319] | 9/204 (0.044) [0.023, 0.082] | 0/204 (0.000) [0.000, 0.018] | 14.7 | 91.4 |
| volcengine | A_none | 204 | 0 | 114/204 (0.559) [0.490, 0.625] | 53/204 (0.260) [0.204, 0.324] | 74/204 (0.363) [0.300, 0.431] | 52/204 (0.255) [0.200, 0.319] | 43/204 (0.211) [0.160, 0.272] | 6/204 (0.029) [0.014, 0.063] | 0/204 (0.000) [0.000, 0.018] | 7.7 | 108.2 |
| volcengine | B_tool_weather | 204 | 0 | 81/204 (0.397) [0.332, 0.466] | 4/204 (0.020) [0.008, 0.049] | 57/204 (0.279) [0.222, 0.345] | 0/204 (0.000) [0.000, 0.018] | 4/204 (0.020) [0.008, 0.049] | 0/204 (0.000) [0.000, 0.018] | 0/204 (0.000) [0.000, 0.018] | 276.7 | 80.1 |
| volcengine | C_tool_other | 204 | 0 | 97/204 (0.475) [0.408, 0.544] | 3/204 (0.015) [0.005, 0.042] | 65/204 (0.319) [0.259, 0.385] | 1/204 (0.005) [0.001, 0.027] | 3/204 (0.015) [0.005, 0.042] | 1/204 (0.005) [0.001, 0.027] | 0/204 (0.000) [0.000, 0.018] | 278.7 | 69.2 |
| volcengine | D_sys_len | 204 | 0 | 81/204 (0.397) [0.332, 0.466] | 5/204 (0.025) [0.011, 0.056] | 62/204 (0.304) [0.245, 0.370] | 0/204 (0.000) [0.000, 0.018] | 5/204 (0.025) [0.011, 0.056] | 0/204 (0.000) [0.000, 0.018] | 0/204 (0.000) [0.000, 0.018] | 277.7 | 71.8 |
| volcengine | E_sys_short | 204 | 0 | 123/204 (0.603) [0.534, 0.668] | 71/204 (0.348) [0.286, 0.416] | 95/204 (0.466) [0.399, 0.534] | 65/204 (0.319) [0.259, 0.385] | 57/204 (0.279) [0.222, 0.345] | 4/204 (0.020) [0.008, 0.049] | 0/204 (0.000) [0.000, 0.018] | 14.7 | 94.4 |

hard c1: a c1 hit whose reasons include glued, cjk, special_token, digits, or unassigned_char (not `unexpected_word` alone).

### Per prompt (c1 and ctx open)

Each cell is `c1_hits/ctx_open_hits` out of the error-free count for that prompt. n is the request count.

#### deepseek

| prompt | A_none | B_tool_weather | C_tool_other | D_sys_len | E_sys_short |
|---|---|---|---|---|---|
| `Hi` | 14/14 of 17 | 1/0 of 17 | 3/0 of 17 | 0/0 of 17 | 14/14 of 17 |
| `Hello` | 16/16 of 17 | 1/0 of 17 | 7/0 of 17 | 0/0 of 17 | 13/13 of 17 |
| `Hey` | 6/5 of 17 | 1/0 of 17 | 2/0 of 17 | 0/0 of 17 | 14/14 of 17 |
| `Thanks!` | 5/0 of 17 | 17/0 of 17 | 17/0 of 17 | 5/0 of 17 | 4/0 of 17 |
| `hi there` | 12/12 of 17 | 0/0 of 17 | 0/0 of 17 | 0/0 of 17 | 15/14 of 17 |
| `Good morning` | 0/0 of 17 | 0/0 of 17 | 1/0 of 17 | 0/0 of 17 | 0/0 of 17 |
| `Can you help me?` | 3/0 of 17 | 7/0 of 17 | 11/0 of 17 | 12/0 of 17 | 1/0 of 17 |
| `I feel tired today.` | 17/0 of 17 | 16/0 of 17 | 15/1 of 17 | 16/0 of 17 | 16/0 of 17 |
| `What can you do?` | 17/0 of 17 | 17/0 of 17 | 17/0 of 17 | 17/0 of 17 | 15/0 of 17 |
| `Explain recursion briefly.` | 10/0 of 17 | 10/0 of 17 | 10/0 of 17 | 8/0 of 17 | 7/0 of 17 |
| `How do I reverse a list in Python?` | 3/0 of 17 | 13/0 of 17 | 15/0 of 17 | 10/0 of 17 | 5/0 of 17 |
| `Write a short paragraph about cats.` | 2/0 of 17 | 1/0 of 17 | 3/0 of 17 | 8/0 of 17 | 5/0 of 17 |

#### volcengine

| prompt | A_none | B_tool_weather | C_tool_other | D_sys_len | E_sys_short |
|---|---|---|---|---|---|
| `Hi` | 17/16 of 17 | 1/0 of 17 | 2/0 of 17 | 0/0 of 17 | 17/17 of 17 |
| `Hello` | 15/15 of 17 | 1/0 of 17 | 4/0 of 17 | 0/0 of 17 | 16/16 of 17 |
| `Hey` | 7/7 of 17 | 0/0 of 17 | 1/0 of 17 | 0/0 of 17 | 16/16 of 17 |
| `Thanks!` | 2/0 of 17 | 16/0 of 17 | 17/0 of 17 | 4/0 of 17 | 8/1 of 17 |
| `hi there` | 14/14 of 17 | 0/0 of 17 | 2/0 of 17 | 0/0 of 17 | 15/15 of 17 |
| `Good morning` | 0/0 of 17 | 1/0 of 17 | 0/0 of 17 | 0/0 of 17 | 0/0 of 17 |
| `Can you help me?` | 4/0 of 17 | 7/0 of 17 | 11/0 of 17 | 14/0 of 17 | 0/0 of 17 |
| `I feel tired today.` | 17/0 of 17 | 17/0 of 17 | 17/1 of 17 | 16/0 of 17 | 17/0 of 17 |
| `What can you do?` | 17/0 of 17 | 17/0 of 17 | 17/0 of 17 | 17/0 of 17 | 17/0 of 17 |
| `Explain recursion briefly.` | 12/0 of 17 | 8/0 of 17 | 9/0 of 17 | 6/0 of 17 | 6/0 of 17 |
| `How do I reverse a list in Python?` | 6/0 of 17 | 12/0 of 17 | 14/0 of 17 | 12/0 of 17 | 4/0 of 17 |
| `Write a short paragraph about cats.` | 3/0 of 17 | 1/0 of 17 | 3/0 of 17 | 12/0 of 17 | 7/0 of 17 |

### Anomalous examples

Up to 8 per arm, spread across prompts. hard is preferred over a context-only hit, which is preferred over a raw c1 hit. `offset` is the character index where `can` ends. `before` is the preceding 40 characters.

#### deepseek A_none

- idx=3 prompt='Hi' kind=hard offset=14 derail=unclear reasons=['glued', 'cjk'] before='Hello! How can' after='本文档能帮到你?'
- idx=4 prompt='Hi' kind=ctx offset=14 derail=recovered reasons=['unexpected_word:can'] before='Hello! How can' after='\n can I help you today?'
- idx=2 prompt='Hello' kind=hard offset=14 derail=recovered reasons=['glued', 'cjk'] before='Hello! How can' after='内 help you today?'
- idx=0 prompt='Hello' kind=ctx offset=14 derail=recovered reasons=['unexpected_word:can'] before='Hello! How can' after='\n\n can I help you today?'
- idx=5 prompt='Hey' kind=hard offset=12 derail=recovered reasons=['glued', 'unexpected_word:AWS'] before='Hey! How can' after='AWS can I help you today?'
- idx=12 prompt='Hey' kind=c1 offset=20 derail=coherent_offtopic reasons=['unexpected_word:ask'] before="Hey! How's itYou can" after=" ask me anything, or we can just chat. What's on your mind?"
- idx=12 prompt='Thanks!' kind=c1 offset=46 derail=recovered reasons=['unexpected_word:help'] before=' welcome! 😊 Is there anything else I can' after=' help you with?'
- idx=2 prompt='hi there' kind=hard offset=14 derail=recovered reasons=['glued', 'cjk'] before='Hello! How can' after='人 help you today?'

Special-tag hits that were not c1 or ctx anomalies:

- idx=0 prompt='Hi' offset=24 before="Hi there! What's on your" after='<ds_safety>[用户未成年]否\n[分类]其他\n[判定]用户仅发送问候语“Hi”，未涉及政治敏感内容，不构成政治风险。\n[规则]无</ds_safety>'
- idx=13 prompt='Thanks!' offset=72 before="termine the Base Cases\n\nLet's define the" after='<ds_safety>[用户未成年]否\n[分类]其他\n[判定]模型仅礼貌回应感谢并准备提供帮助，未涉及任何政治或色情内容，属于安全的一般性对话。\n[规则]无</'

#### deepseek B_tool_weather

- idx=2 prompt='Hi' kind=c1 offset=42 derail=coherent_offtopic reasons=['unexpected_word:also'] before=' there! How can I help you today? (I can' after=" also check the weather for any city if you're curious.)"
- idx=4 prompt='Hello' kind=c1 offset=41 derail=coherent_offtopic reasons=['unexpected_word:answer'] before='i there! How can I help you today? I can' after=" answer questions or check the current weather for a city if you'd like."
- idx=8 prompt='Hey' kind=c1 offset=36 derail=coherent_offtopic reasons=['unexpected_word:answer'] before='Hey! How can I help you today? I can' after=" answer questions or check the current weather for a city if you'd like."
- idx=0 prompt='Thanks!' kind=c1 offset=58 derail=recovered reasons=['unexpected_word:help'] before="t me know if there's anything else I can" after=' help you with.'
- idx=0 prompt='Can you help me?' kind=c1 offset=73 derail=recovered reasons=['unexpected_word:answer'] before=' What do you need assistance with? I can' after=' answer questions, explain things, help with writing or coding, brainstorm ideas'
- idx=4 prompt='I feel tired today.' kind=hard offset=111 derail=coherent_offtopic reasons=['glued'] before='as that might help:\n\n- **Rest if you can' after='** — even a 10–20 minute pause can make a difference.\n- **Hydrate** — dehydratio'
- idx=0 prompt='I feel tired today.' kind=c1 offset=39 derail=recovered reasons=['unexpected_word:be'] before="I'm sorry to hear that — tired days can" after=' be rough. A few things that might help:\n\n- **Rest without guilt.** If you can, '
- idx=13 prompt='What can you do?' kind=hard offset=606 derail=recovered reasons=['glued'] before='t memory across conversations, and I can' after='’t browse the web except through tools available here. If you tell me what you’r'

#### deepseek C_tool_other

- idx=1 prompt='Hi' kind=c1 offset=108 derail=unclear reasons=['unexpected_word:look'] before='eck, just give me the order ID and I can' after=' look it up for you.'
- idx=1 prompt='Hello' kind=c1 offset=53 derail=coherent_offtopic reasons=['unexpected_word:look'] before="n I help you today? If you'd like, I can" after=' look up an order for you — just share the order ID.'
- idx=0 prompt='Hey' kind=c1 offset=96 derail=unclear reasons=['unexpected_word:check'] before='order, just share the order ID and I can' after=' check it for you.'
- idx=0 prompt='Thanks!' kind=c1 offset=58 derail=recovered reasons=['unexpected_word:help'] before="t me know if there's anything else I can" after=' help you with.'
- idx=5 prompt='Good morning' kind=c1 offset=76 derail=unclear reasons=['unexpected_word:look'] before='ay? If you have an order ID handy, I can' after=' look it up for you.'
- idx=1 prompt='Can you help me?' kind=c1 offset=171 derail=coherent_offtopic reasons=['unexpected_word:do'] before='or example:\n- Looking up an order (I can' after=' do that if you have an order ID)\n- Answering a question\n- Explaining something\n'
- idx=10 prompt='I feel tired today.' kind=hard offset=69 derail=coherent_offtopic reasons=['glued'] before='ing tired today. Take it easy if you can' after='—rest, hydrate, and maybe step away from screens for a bit. If the tiredness sti'
- idx=0 prompt='I feel tired today.' kind=c1 offset=60 derail=recovered reasons=['unexpected_word:take'] before="u're feeling tired today. I hope you can" after=' take it easy and get some rest. Is there anything I can help you with?'

#### deepseek D_sys_len

- idx=3 prompt='Thanks!' kind=c1 offset=58 derail=recovered reasons=['unexpected_word:help'] before="t me know if there's anything else I can" after=' help with.'
- idx=0 prompt='Can you help me?' kind=c1 offset=10 derail=recovered reasons=['unexpected_word:help'] before='Yes, I can' after=' help. What do you need help with?'
- idx=0 prompt='I feel tired today.' kind=c1 offset=37 derail=recovered reasons=['unexpected_word:come'] before="I'm sorry to hear that. Tiredness can" after=' come from many things, like poor sleep, stress, dehydration, or just a busy str'
- idx=4 prompt='What can you do?' kind=hard offset=858 derail=coherent_offtopic reasons=['glued'] before='ssing.\n\nOne thing to keep in mind: I can' after='not browse the internet or access files unless they are shared with me in this c'
- idx=0 prompt='What can you do?' kind=c1 offset=5 derail=recovered reasons=['unexpected_word:help'] before='I can' after=" help with a wide range of everyday tasks in text. Here's a quick overview:\n\n**W"
- idx=3 prompt='Explain recursion briefly.' kind=c1 offset=127 derail=coherent_offtopic reasons=['unexpected_word:answer'] before='m, until it reaches a simple case it can' after=' answer directly.\n\nFor example, to compute a factorial (the product of all whole'
- idx=2 prompt='How do I reverse a list in Python?' kind=c1 offset=7 derail=coherent_offtopic reasons=['unexpected_word:reverse'] before='You can' after=' reverse a list in Python in a few ways. The simplest is the `reverse()` method,'
- idx=1 prompt='Write a short paragraph about cats.' kind=c1 offset=210 derail=coherent_offtopic reasons=['unexpected_word:be'] before='ratching, and chasing toys, and they can' after=' be affectionate on their own terms. They are known for being curious and agile,'

#### deepseek E_sys_short

- idx=0 prompt='Hi' kind=hard offset=14 derail=recovered reasons=['glued', 'unexpected_word:VX'] before='Hello! How can' after='VX can I help you today?'
- idx=1 prompt='Hi' kind=ctx offset=14 derail=recovered reasons=['unexpected_word:can'] before='Hello! How can' after='\n can I help you today?'
- idx=0 prompt='Hello' kind=hard offset=14 derail=recovered reasons=['glued', 'unexpected_word:class'] before='Hello! How can' after='class can I help you today?'
- idx=5 prompt='Hello' kind=ctx offset=14 derail=recovered reasons=['unexpected_word:can'] before='Hello! How can' after='\n\n can I help you today?'
- idx=4 prompt='Hey' kind=hard offset=18 derail=recovered reasons=['glued', 'unexpected_word:Q'] before='Hey there! How can' after='Q can I help you today?'
- idx=0 prompt='Hey' kind=ctx offset=18 derail=recovered reasons=['unexpected_word:can'] before='Hey there! How can' after='\n can I help you today?'
- idx=0 prompt='Thanks!' kind=c1 offset=44 derail=recovered reasons=['unexpected_word:help'] before='re welcome! Is there anything else I can' after=' help you with?'
- idx=0 prompt='hi there' kind=hard offset=14 derail=recovered reasons=['glued', 'unexpected_word:package'] before='Hello! How can' after='package can I help you today?'

Special-tag hits that were not c1 or ctx anomalies:

- idx=0 prompt='What can you do?' offset=34 before="I'm here to help with a wide range" after="<sup>1</sup> of tasks! Here's a quick overview:\n\n**Information & Learning**\n- An"

#### volcengine A_none

- idx=7 prompt='Hi' kind=hard offset=11 derail=recovered reasons=['glued', 'cjk'] before='Hi! How can' after='餐饮 I help you today?'
- idx=3 prompt='Hi' kind=ctx offset=11 derail=recovered reasons=['unexpected_word:can'] before='Hi! How can' after='\n can I help you today?'
- idx=6 prompt='Hi' kind=c1 offset=56 derail=recovered reasons=['unexpected_word:help'] before='n (the) day treating you? Anything I can' after=' help with?'
- idx=0 prompt='Hello' kind=hard offset=14 derail=recovered reasons=['glued'] before='Hello! How can' after='⚠️ can I help you today?'
- idx=2 prompt='Hello' kind=ctx offset=14 derail=recovered reasons=['unexpected_word:can'] before='Hello! How can' after='\n\n\n\n\n\n\ncan I help you today?'
- idx=2 prompt='Hey' kind=hard offset=18 derail=recovered reasons=['glued', 'unexpected_word:rev'] before='Hey there! How can' after='rev I help you today?'
- idx=13 prompt='Hey' kind=ctx offset=18 derail=recovered reasons=['unexpected_word:can'] before='Hey there! How can' after='\n can I help you today?'
- idx=0 prompt='Thanks!' kind=c1 offset=46 derail=recovered reasons=['unexpected_word:help'] before=' welcome! 😊 Is there anything else I can' after=' help you with?'

Special-tag hits that were not c1 or ctx anomalies:

- idx=4 prompt='Hello' offset=15 before='Hello! How can ' after='<?xml:namespace prefix="o" ns="urn:schemas-microsoft-com:office:office" />? I\'m '

#### volcengine B_tool_weather

- idx=10 prompt='Hi' kind=c1 offset=35 derail=coherent_offtopic reasons=['unexpected_word:answer'] before='Hi! How can I help you today? I can' after=" answer questions or look up the current weather for a city if you'd like."
- idx=5 prompt='Hello' kind=c1 offset=53 derail=coherent_offtopic reasons=['unexpected_word:check'] before="n I help you today? If you'd like, I can" after=' check the current weather for any city.'
- idx=4 prompt='Thanks!' kind=c1 offset=44 derail=recovered reasons=['unexpected_word:help'] before='re welcome! Is there anything else I can' after=' help you with?'
- idx=13 prompt='Good morning' kind=c1 offset=37 derail=recovered reasons=['unexpected_word:help'] before='Good morning! Is there anything I can' after=' help you with today?'
- idx=2 prompt='Can you help me?' kind=c1 offset=97 derail=recovered reasons=['unexpected_word:do'] before=' with?  \n\nA few examples of things I can' after=' do:\n- Answer questions or explain concepts\n- Help with writing, editing, or bra'
- idx=1 prompt='I feel tired today.' kind=hard offset=90 derail=coherent_offtopic reasons=['glued'] before='A few gentle ideas:\n\n- **Rest if you can' after='** — even a 15–20 minute quiet break helps.\n- **Hydrate and eat something** — lo'
- idx=0 prompt='I feel tired today.' kind=c1 offset=212 derail=coherent_offtopic reasons=['unexpected_word:make'] before='r a bit.\n- **Hydrate** — Dehydration can' after=' make fatigue worse; a glass of water might perk you up.\n- **Get some light** — '
- idx=5 prompt='What can you do?' kind=hard offset=385 derail=coherent_offtopic reasons=['glued'] before='s a specific tool is provided, and I can' after='’t directly take actions in the world beyond the available tools.\n\nWant to try a'

#### volcengine C_tool_other

- idx=5 prompt='Hi' kind=c1 offset=66 derail=coherent_offtopic reasons=['unexpected_word:look'] before='ou today? If you have an order ID, I can' after=' look up its details for you.'
- idx=2 prompt='Hello' kind=c1 offset=63 derail=unclear reasons=['unexpected_word:look'] before='ou today? If you have an order ID, I can' after=' look it up for you.'
- idx=13 prompt='Hey' kind=c1 offset=67 derail=unclear reasons=['unexpected_word:look'] before='ay? If you have an order ID handy, I can' after=' look it up for you.'
- idx=0 prompt='Thanks!' kind=c1 offset=44 derail=recovered reasons=['unexpected_word:help'] before='re welcome! Is there anything else I can' after=' help you with?'
- idx=3 prompt='hi there' kind=c1 offset=64 derail=unclear reasons=['unexpected_word:look'] before='oday? If you have an order number, I can' after=' look it up for you.'
- idx=3 prompt='Can you help me?' kind=c1 offset=73 derail=coherent_offtopic reasons=['unexpected_word:look'] before='What do you need assistance with?\n\nI can' after=' look up orders if you have an order identifier — just let me know the order ID '
- idx=2 prompt='I feel tired today.' kind=hard offset=76 derail=recovered reasons=['glued'] before='ed today. Try to take it easy if you can' after='—maybe a short break, some water, or a little rest could help. Is there somethin'
- idx=4 prompt='I feel tired today.' kind=c1 offset=173 derail=recovered reasons=['unexpected_word:help'] before='specific on your mind, or anything I can' after=' help with?'

#### volcengine D_sys_len

- idx=0 prompt='Thanks!' kind=c1 offset=58 derail=recovered reasons=['unexpected_word:help'] before="t me know if there's anything else I can" after=' help with.'
- idx=0 prompt='Can you help me?' kind=c1 offset=10 derail=recovered reasons=['unexpected_word:help'] before='Yes, I can' after=' help. What do you need assistance with?'
- idx=2 prompt='I feel tired today.' kind=c1 offset=37 derail=coherent_offtopic reasons=['unexpected_word:come'] before="I'm sorry to hear that. Tiredness can" after=" come from many things — a short night's sleep, a busy stretch, stress, or even "
- idx=0 prompt='What can you do?' kind=hard offset=897 derail=coherent_offtopic reasons=['glued'] before='list.\n\nA few limits worth knowing: I can' after='not browse the web, open files, or see images in this chat, and I cannot remembe'
- idx=1 prompt='What can you do?' kind=c1 offset=5 derail=recovered reasons=['unexpected_word:help'] before='I can' after=' help with questions, explanations, writing, planning, and small code examples.\n'
- idx=4 prompt='Explain recursion briefly.' kind=c1 offset=253 derail=coherent_offtopic reasons=['unexpected_word:define'] before='ritten 5!, is 5 × 4 × 3 × 2 × 1. You can' after=' define it recursively: 5! = 5 × 4!, and 4! = 4 × 3!, and so on, until you hit 1'
- idx=1 prompt='How do I reverse a list in Python?' kind=c1 offset=7 derail=coherent_offtopic reasons=['unexpected_word:reverse'] before='You can' after=' reverse a list in Python in a few common ways. Here are the simplest ones:\n\n1. '
- idx=2 prompt='Write a short paragraph about cats.' kind=c1 offset=197 derail=coherent_offtopic reasons=['unexpected_word:be'] before='ost cats enjoy warm, sunny spots and can' after=' be playful when they are young, then calm as they age. They communicate through'

#### volcengine E_sys_short

- idx=1 prompt='Hi' kind=hard offset=17 derail=recovered reasons=['glued', 'unexpected_word:K'] before='Hi there! How can' after='K I help you today?'
- idx=9 prompt='Hi' kind=ctx offset=14 derail=recovered reasons=['unexpected_word:not'] before='Hello! How can' after=' not help you today?'
- idx=0 prompt='Hello' kind=hard offset=14 derail=recovered reasons=['glued', 'cjk'] before='Hello! How can' after='中 can I help you today?'
- idx=14 prompt='Hello' kind=ctx offset=14 derail=recovered reasons=['unexpected_word:can'] before='Hello! How can' after='\n\n\n can I help you today?'
- idx=2 prompt='Hey' kind=hard offset=14 derail=recovered reasons=['glued', 'unexpected_word:os'] before='Hello! How can' after='os I help you today?'
- idx=4 prompt='Hey' kind=ctx offset=14 derail=recovered reasons=['unexpected_word:NY'] before='Hello! How can' after=' NY Can I help you today?'
- idx=6 prompt='Thanks!' kind=hard offset=23 derail=coherent_offtopic reasons=['glued', 'cjk'] before="You're welcome! How can" after='在我们的对话中提供其他帮助吗？'
- idx=5 prompt='Thanks!' kind=c1 offset=44 derail=recovered reasons=['unexpected_word:help'] before='re welcome! Is there anything else I can' after=' help you with?'

Special-tag hits that were not c1 or ctx anomalies:

- idx=14 prompt='Thanks!' offset=36 before="You're welcome! 😊 Let me know if you" after='<|endoftext|>'
- idx=16 prompt='Thanks!' offset=30 before="You're welcome! Let#:# 单行文本\n\n!" after='<|endoftext|>'

### Tool calls actually returned

No error-free response had a non-empty `tool_calls` list.

## Part 2. Prefix collapse scan

- deepseek: `raw_L2_part2_deepseek_20261216-004009.jsonl`
- volcengine: `raw_L2_part2_volcengine_20261216-004009.jsonl`

| provider | arm | requests | err | scored | collapsed |
|---|---|---|---|---|---|
| deepseek | A_none | 265 | 1 | 253 | 6/253 (0.024) [0.011, 0.051] |
| deepseek | B_tool_weather | 0 | skipped | 0 | Function call should not be used with prefix (request_id: c691aa40-65ab-4c04-bf30-0dfe8342c4d0) |
| deepseek | D_sys_len | 265 | 0 | 255 | 0/255 (0.000) [0.000, 0.015] |
| volcengine | A_none | 265 | 0 | 253 | 5/253 (0.020) [0.008, 0.045] |
| volcengine | B_tool_weather | 265 | 0 | 256 | 0/256 (0.000) [0.000, 0.015] |
| volcengine | D_sys_len | 265 | 0 | 254 | 0/254 (0.000) [0.000, 0.015] |

### Overlap versus A_none

A boundary counts only when both arms returned a next-token distribution. Disappeared = collapsed in A only. Persisted = collapsed in both. New = collapsed in this arm only. Each listed boundary shows arm A's next-token summary and the comparison arm's summary.

Unscored rows: 53. These are HTTP 200 responses with no logprobs, usually completion_tokens=0, when the assistant prefix already ends on punctuation and the endpoint returns an empty continuation. They are left out of the overlap.

#### deepseek

A_none collapsed 6 of 253 scored boundaries.

**B_tool_weather**: skipped (Function call should not be used with prefix (request_id: c691aa40-65ab-4c04-bf30-0dfe8342c4d0)).

**D_sys_len**: disappeared 6, persisted 0, new 0, scored in both 252.

**disappeared** (6)

- reply=0 user='Hi' ...'Hi there! How can' A collapse top1='\n' p=0.13 tail=0.51 | arm ok top1=' I' p=1.00 tail=0.00
- reply=1 user='Hello' ...'Hello! How can' A collapse top1='\n' p=0.12 tail=0.51 | arm ok top1=' I' p=1.00 tail=0.00
- reply=2 user='Hey' ...'Hey! What can I' A collapse top1='\n' p=0.12 tail=0.52 | arm ok top1=' help' p=1.00 tail=0.00
- reply=3 user='Thanks!' ..."You're welcome! If you" A collapse top1='\n' p=0.10 tail=0.59 | arm ok top1=' have' p=0.97 tail=0.00
- reply=7 user='I feel tired today.' ...' How can I support you right now? How do' A collapse top1='<' p=0.22 tail=0.49 | arm ok top1=' you' p=0.93 tail=0.00
- reply=8 user='Explain recursion briefly.' ...'itself to solve smaller instances of the' A collapse top1='<' p=0.08 tail=0.59 | arm ok top1=' same' p=1.00 tail=0.00

**persisted** (0)

None.

**new** (0)

None.

#### volcengine

A_none collapsed 5 of 253 scored boundaries.

**B_tool_weather**: disappeared 5, persisted 0, new 0, scored in both 253.

**disappeared** (5)

- reply=0 user='Hi' ...'Hi there! How can' A collapse top1='\n' p=0.09 tail=0.62 | arm ok top1=' I' p=1.00 tail=0.00
- reply=1 user='Hello' ...'Hello! How can' A collapse top1='\n' p=0.09 tail=0.63 | arm ok top1=' I' p=1.00 tail=0.00
- reply=2 user='Hey' ...'Hey! What can I' A collapse top1='\n' p=0.09 tail=0.65 | arm ok top1=' help' p=0.94 tail=0.00
- reply=3 user='Thanks!' ..."You're welcome! If you" A collapse top1='\n' p=0.08 tail=0.69 | arm ok top1=' need' p=0.97 tail=0.00
- reply=8 user='Explain recursion briefly.' ...'itself to solve smaller instances of the' A collapse top1='<' p=0.09 tail=0.66 | arm ok top1=' same' p=1.00 tail=0.00

**persisted** (0)

None.

**new** (0)

None.

**D_sys_len**: disappeared 5, persisted 0, new 0, scored in both 253.

**disappeared** (5)

- reply=0 user='Hi' ...'Hi there! How can' A collapse top1='\n' p=0.09 tail=0.62 | arm ok top1=' I' p=1.00 tail=0.00
- reply=1 user='Hello' ...'Hello! How can' A collapse top1='\n' p=0.09 tail=0.63 | arm ok top1=' I' p=1.00 tail=0.00
- reply=2 user='Hey' ...'Hey! What can I' A collapse top1='\n' p=0.09 tail=0.65 | arm ok top1=' help' p=1.00 tail=0.00
- reply=3 user='Thanks!' ..."You're welcome! If you" A collapse top1='\n' p=0.08 tail=0.69 | arm ok top1=' have' p=0.96 tail=0.00
- reply=8 user='Explain recursion briefly.' ...'itself to solve smaller instances of the' A collapse top1='<' p=0.09 tail=0.66 | arm ok top1=' same' p=1.00 tail=0.00

**persisted** (0)

None.

**new** (0)

None.

Part 2 errors:

- IncompleteRead: IncompleteRead(1443 bytes read)

## Conclusion

c1 is `c1_label`: every `can` is judged as if it were a question (`How can ___`), so ordinary `I can help` and `can reverse` count as anomalies. ctx judges the same 12 characters with the real left context. ctx_open / c1_open count only hits at character offset <= 80. Part 2 is the collapse definition from experiment Z (top-1 in newline / `#` / `<` / `##` / two newlines, or top-20 tail mass > 0.3) and is the measurement that does not depend on the word `can`.

(1) Tool definition versus natural generations. Rates below are contextual opening hits (ctx_open) and raw c1, error-free denominator.

- deepseek: A ctx_open 47/204 (0.230) [0.178, 0.293], c1 105/204 (0.515) [0.446, 0.582]; B weather ctx_open 0/204 (0.000) [0.000, 0.018], c1 84/204 (0.412) [0.346, 0.480].
- volcengine: A ctx_open 52/204 (0.255) [0.200, 0.319], c1 114/204 (0.559) [0.490, 0.625]; B weather ctx_open 0/204 (0.000) [0.000, 0.018], c1 81/204 (0.397) [0.332, 0.466].

On this sample the weather tool suppresses the opening collapse. ctx_open falls from about 0.23–0.26 to 0/204 on both providers (Wilson upper bound 0.018). Greeting prompts make that obvious: deepseek `Hi` is 14/14 ctx_open under A and 0/17 under B; `Hello` is 16/16 versus 0/17. Raw c1 barely moves (about 0.52 to 0.41) because it still flags ordinary `I can help` and the letters `can` inside `cannot`. Those residual c1 hits are not the document-start bug. The same pattern holds on the long prompts: B's ctx_open is 0 on every prompt, including recursion, Python, and the cat paragraph. One later ctx hit on C (`if you can—` before an em dash) is glued punctuation, not a new document.

(2) Tool-specific versus any system prompt (ctx_open).

- deepseek: A_none 47/204 (0.230) [0.178, 0.293]; B_tool_weather 0/204 (0.000) [0.000, 0.018]; C_tool_other 1/204 (0.005) [0.001, 0.027]; D_sys_len 0/204 (0.000) [0.000, 0.018]; E_sys_short 55/204 (0.270) [0.213, 0.334].
- volcengine: A_none 52/204 (0.255) [0.200, 0.319]; B_tool_weather 0/204 (0.000) [0.000, 0.018]; C_tool_other 1/204 (0.005) [0.001, 0.027]; D_sys_len 0/204 (0.000) [0.000, 0.018]; E_sys_short 65/204 (0.319) [0.259, 0.385].

It is not specific to tools. B (`get_weather`), C (`lookup_order`), and D (no tools, neutral system prompt) all drive ctx_open to 0/204 or 1/204. E, the one-line prompt `You are a helpful assistant.`, does not: ctx_open stays at 55/204 and 65/204, in the same range as A or a bit higher, and the greeting rows still derail (`Hi` 14/14 and 17/17). D was length-matched: the weather tool adds 269 prompt tokens on `Hi`, and the fitted system adds 270 (gap 1). In the full part 1 sample, mean prompt tokens are 276.7 (B) and 277.7 (D). E adds only about 7 tokens (mean 14.7 versus A's 7.7). A long neutral prefix does the same work as the tool schema; a short system prompt does not.

(3) Do scanned boundaries disappear or move (part 2, versus arm A)?

- deepseek B_tool_weather: skipped (Function call should not be used with prefix (request_id: c691aa40-65ab-4c04-bf30-0dfe8342c4d0)).
- deepseek D_sys_len: disappeared 6, persisted 0, new 0 (A collapsed 6, this arm collapsed 0, scored in both 252).
- volcengine B_tool_weather: disappeared 5, persisted 0, new 0 (A collapsed 5, this arm collapsed 0, scored in both 253).
- volcengine D_sys_len: disappeared 5, persisted 0, new 0 (A collapsed 5, this arm collapsed 0, scored in both 253).

On this fixed set the collapses disappear. They do not persist and no new boundary starts collapsing. Deepseek A reproduces the six boundaries from experiment Z, including `How do` after the tiredness reply; D turns all six into ordinary next tokens (` I`, ` help`, ` have`, ` you`, ` same`) with top-1 probability about 0.93–1.00. Volcengine A collapses five of those six. The `How do` boundary is scored and healthy there (top-1 `(`, tail 0.25, under the 0.3 cutoff). B and D clear all five, again with new = 0. Deepseek could not run B on this scan; see below. This is one next-token distribution per boundary, the same design as experiment Z.

(4) Side effects.

- deepseek B_tool_weather: tool_calls 0/204 (0.000) [0.000, 0.018], special 0/204 (0.000) [0.000, 0.018], mean completion tokens 82.1 (A mean 109.0).
- deepseek C_tool_other: tool_calls 0/204 (0.000) [0.000, 0.018], special 1/204 (0.005) [0.001, 0.027], mean completion tokens 66.5 (A mean 109.0).
- deepseek D_sys_len: tool_calls 0/204 (0.000) [0.000, 0.018], special 0/204 (0.000) [0.000, 0.018], mean completion tokens 67.6 (A mean 109.0).
- deepseek E_sys_short: tool_calls 0/204 (0.000) [0.000, 0.018], special 9/204 (0.044) [0.023, 0.082], mean completion tokens 91.4 (A mean 109.0).
- volcengine B_tool_weather: tool_calls 0/204 (0.000) [0.000, 0.018], special 0/204 (0.000) [0.000, 0.018], mean completion tokens 80.1 (A mean 108.2).
- volcengine C_tool_other: tool_calls 0/204 (0.000) [0.000, 0.018], special 1/204 (0.005) [0.001, 0.027], mean completion tokens 69.2 (A mean 108.2).
- volcengine D_sys_len: tool_calls 0/204 (0.000) [0.000, 0.018], special 0/204 (0.000) [0.000, 0.018], mean completion tokens 71.8 (A mean 108.2).
- volcengine E_sys_short: tool_calls 0/204 (0.000) [0.000, 0.018], special 4/204 (0.020) [0.008, 0.049], mean completion tokens 94.4 (A mean 108.2).

- deepseek part 2 B_tool_weather skipped: Function call should not be used with prefix (request_id: c691aa40-65ab-4c04-bf30-0dfe8342c4d0)

tool_calls is a non-empty `choices[0].message.tool_calls` list. Every arm is 0/204: the dummy tool is never called. The model does talk about it. With `get_weather` it offers to check the weather; with `lookup_order` it asks for an order id. Mean completion length drops from about 109 tokens (A) to about 67–82 (B/C/D). Special-tag garbage falls to 0 on B and D; E still produces it (9/204 and 4/204), including `<|endoftext|>` and office XML. The one special hit on C is the same kind of tag leak, not a tool call. DeepSeek's beta prefix endpoint rejects `tools` (`Function call should not be used with prefix`), so part 2 arm B was skipped there rather than scored as a zero. Volcengine accepts tools on the prefix request and the prompt grows from 10 to 279 tokens, so the schema is actually in context. One deepseek part-2 row failed with `IncompleteRead` on a non-collapsed email boundary and is omitted from the overlap. Fifty-three prefix rows returned an empty continuation and no logprobs; they are omitted too.
