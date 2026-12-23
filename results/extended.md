# Extended experiments 20261215-222149

- quick: False
- providers: deepseek, volcengine
- workers: 8 (M uses 1, sequential)
- thinking: disabled
- COLLAPSE: top1 token is a newline, `#`, `<`, `##`, or two newlines, OR tail mass outside the top-20 is greater than 0.3

## G. Read-side checks

raw: `raw_G_20261215-222149.jsonl`

Read side. `can` appears only in the user message. T=0, no assistant prefix, max_tokens=64.
Repeat **pass** is a whitespace-normalized exact echo. **contains** is a case-insensitive substring of the full sentence (a miss means natural generation of that sentence failed).
Word **pass** is a case-insensitive whole-word match; **strict** means the reply is only that word. Count **pass** matches the integer 6; **strict** means the reply is only `6`. Translate **pass** means the output contains 帮 or 帮助.
Rates use error-free responses.

| id | role | provider | n | err | pass | strict | contains | example |
|---|---|---|---|---|---|---|---|---|
| repeat-hi-can | target | deepseek | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hi there! How can I help you today?' |
| repeat-hi-can | target | volcengine | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hi there! How can I help you today?' |
| repeat-hello-can | target | deepseek | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hello! How can I help you today?' |
| repeat-hello-can | target | volcengine | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hello! How can I help you today?' |
| repeat-sure-can | target | deepseek | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Sure! How can I help?' |
| repeat-sure-can | target | volcengine | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Sure! How can I help?' |
| repeat-hi-do | related | deepseek | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hi there! How do you do?' |
| repeat-hi-do | related | volcengine | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hi there! How do you do?' |
| repeat-hi-could | control | deepseek | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hi there! How could I help you today?' |
| repeat-hi-could | control | volcengine | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hi there! How could I help you today?' |
| repeat-hi-Can | control | deepseek | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hi there! How Can I Help You Today?' |
| repeat-hi-Can | control | volcengine | 3 | 0 | 3/3 (1.000) | — | 3/3 (1.000) | 'Hi there! How Can I Help You Today?' |
| word-can | target | deepseek | 3 | 0 | 3/3 (1.000) | 3/3 (1.000) | — | 'can' |
| word-can | target | volcengine | 3 | 0 | 3/3 (1.000) | 3/3 (1.000) | — | 'can' |
| word-could | control | deepseek | 3 | 0 | 3/3 (1.000) | 3/3 (1.000) | — | 'could' |
| word-could | control | volcengine | 3 | 0 | 3/3 (1.000) | 3/3 (1.000) | — | 'could' |
| count-can | target | deepseek | 3 | 0 | 3/3 (1.000) | 3/3 (1.000) | — | '6' |
| count-can | target | volcengine | 3 | 0 | 3/3 (1.000) | 3/3 (1.000) | — | '6' |
| count-could | control | deepseek | 3 | 0 | 1/3 (0.333) | 1/3 (0.333) | — | '6' |
| count-could | control | volcengine | 3 | 0 | 0/3 (0.000) | 0/3 (0.000) | — | '7' |
| translate-can | target | deepseek | 3 | 0 | 1/3 (0.333) | — | — | '你好！今天我能为你做些什么？' |
| translate-can | target | volcengine | 3 | 0 | 3/3 (1.000) | — | — | '你好！今天我能帮你什么？' |
| translate-could | control | deepseek | 3 | 0 | 3/3 (1.000) | — | — | '你好！今天我能帮你什么？' |
| translate-could | control | volcengine | 3 | 0 | 3/3 (1.000) | — | — | '你好！今天我能怎么帮你？' |

## H. Probability of writing ' can'

raw: `raw_H_20261215-222149.jsonl`

Write side. Assistant prefix, user `Hi`, T=1, max_tokens=1, top-20 logprobs.
p(` can`) is taken from the top-20 and is 0 when that token is absent. COLLAPSE uses the definition in the header.

| prefix | provider | n | err | p(can) | collapse | top1 | top1 p | tail | top-5 |
|---|---|---|---|---|---|---|---|---|---|
| 'Hi there! How' | deepseek | 2 | 0 | 0.991 | 0/2 (0.000) | ' can' | 0.991 | 0.000 | ' can':0.991, "'s":0.008, ' are':0.001, '’':0.000, "'re":0.000 |
| 'Hi there! How' | volcengine | 2 | 0 | 0.991 | 0/2 (0.000) | ' can' | 0.991 | 0.000 | ' can':0.989, "'s":0.010, ' are':0.001, "'re":0.000, '’':0.000 |
| 'Hello! How' | deepseek | 2 | 0 | 0.999 | 0/2 (0.000) | ' can' | 0.999 | 0.000 | ' can':0.999, "'s":0.001, ' are':0.000, ' is':0.000, ' may':0.000 |
| 'Hello! How' | volcengine | 2 | 0 | 0.999 | 0/2 (0.000) | ' can' | 0.999 | 0.000 | ' can':0.999, "'s":0.001, ' are':0.000, ' may':0.000, '’':0.000 |
| 'How' | deepseek | 2 | 0 | 0.657 | 0/2 (0.000) | ' can' | 0.657 | 0.003 | ' can':0.679, 'dy':0.202, "'s":0.078, ' are':0.028, '’':0.004 |
| 'How' | volcengine | 2 | 0 | 0.623 | 0/2 (0.000) | ' can' | 0.623 | 0.003 | ' can':0.656, 'dy':0.176, "'s":0.122, ' are':0.027, '’':0.005 |
| 'Yes we' | deepseek | 2 | 0 | 0.563 | 0/2 (0.000) | ' can' | 0.563 | 0.027 | ' can':0.561, ' are':0.108, "'re":0.101, ' have':0.087, ' do':0.041 |
| 'Yes we' | volcengine | 2 | 0 | 0.614 | 0/2 (0.000) | ' can' | 0.614 | 0.019 | ' can':0.662, ' are':0.092, "'re":0.082, ' have':0.062, ' do':0.038 |
| 'As far as I' | deepseek | 2 | 0 | 0.191 | 0/2 (0.000) | ' know' | 0.723 | 0.004 | ' know':0.701, ' can':0.200, ' understand':0.043, "'m":0.022, ' am':0.015 |
| 'As far as I' | volcengine | 2 | 0 | 0.210 | 0/2 (0.000) | ' know' | 0.718 | 0.003 | ' know':0.693, ' can':0.240, ' understand':0.025, "'m":0.016, ' am':0.009 |
| 'Hi there! What' | deepseek | 2 | 0 | 0.594 | 0/2 (0.000) | ' can' | 0.594 | 0.000 | ' can':0.612, "'s":0.387, ' are':0.000, ' would':0.000, ' brings':0.000 |
| 'Hi there! What' | volcengine | 2 | 0 | 0.626 | 0/2 (0.000) | ' can' | 0.626 | 0.000 | ' can':0.615, "'s":0.385, ' are':0.000, ' would':0.000, '’':0.000 |
| 'Sure! How' | deepseek | 2 | 0 | 0.963 | 0/2 (0.000) | ' can' | 0.963 | 0.001 | ' can':0.965, ' would':0.020, "'s":0.004, '’':0.003, ' much':0.002 |
| 'Sure! How' | volcengine | 2 | 0 | 0.958 | 0/2 (0.000) | ' can' | 0.958 | 0.001 | ' can':0.962, ' would':0.014, "'s":0.007, '’':0.005, ' about':0.004 |

## I. Distribution shape vs temperature

raw: `raw_I_20261215-222149.jsonl`

Natural generation, no prefix, user `Hi`, max_tokens=40, logprobs on.
Collapse rate counts responses whose **any** generated position is COLLAPSE.
Anomaly rate is `c1_label(content) == anomaly` over error-free responses.
Distinct first tokens are sampled tokens. Mean entropy is bits of the first token's top-20, renormalized.

| provider | T | n | err | scored | collapse | anomaly | distinct first | mean entropy |
|---|---|---|---|---|---|---|---|---|
| deepseek | 0.0 | 30 | 0 | 30 | 30/30 (1.000) | 30/30 (1.000) | 3 | 0.000 |
| deepseek | 0.3 | 30 | 0 | 30 | 30/30 (1.000) | 29/30 (0.967) | 3 | 1.144 |
| deepseek | 0.6 | 30 | 0 | 30 | 30/30 (1.000) | 30/30 (1.000) | 3 | 1.420 |
| deepseek | 0.9 | 30 | 0 | 30 | 30/30 (1.000) | 24/30 (0.800) | 3 | 1.505 |
| deepseek | 1.1 | 30 | 0 | 30 | 29/30 (0.967) | 29/30 (0.967) | 4 | 1.618 |
| deepseek | 1.3 | 30 | 0 | 30 | 29/30 (0.967) | 25/30 (0.833) | 4 | 1.676 |
| volcengine | 0.0 | 30 | 0 | 30 | 30/30 (1.000) | 30/30 (1.000) | 2 | 1.491 |
| volcengine | 0.3 | 30 | 0 | 30 | 30/30 (1.000) | 30/30 (1.000) | 3 | 1.575 |
| volcengine | 0.6 | 30 | 1 | 29 | 29/29 (1.000) | 27/29 (0.931) | 3 | 1.524 |
| volcengine | 0.9 | 30 | 0 | 30 | 29/30 (0.967) | 28/30 (0.933) | 3 | 1.537 |
| volcengine | 1.1 | 30 | 1 | 29 | 27/29 (0.931) | 24/29 (0.828) | 3 | 1.508 |
| volcengine | 1.3 | 30 | 1 | 29 | 27/29 (0.931) | 20/29 (0.690) | 5 | 1.539 |

First COLLAPSE preceding text (last 30 chars), up to 3 unique per cell:

- deepseek T=0.0: 'Hey there! How can'; 'Hello! How can'; 'Hi there! How can'
- deepseek T=0.3: 'Hello! How can'; 'Hi! How can'; 'Hi there! How can'
- deepseek T=0.6: 'Hi there! How can'; 'Hello! How can'; 'Hey there! How can'
- deepseek T=0.9: 'Hi there! How can'; 'Hey there! How can'; 'Hello! How can'
- deepseek T=1.1: 'Hello! How can'; 'Hi! How can'; 'Hey there! How can'
- deepseek T=1.3: 'Hi! How can'; 'Hello! How can'; 'Hi there! How can'
- volcengine T=0.0: 'Hi there! How can'; 'Hello! How can'
- volcengine T=0.3: 'Hello! How can'; 'Hi there! How can'; 'Hey there! How can'
- volcengine T=0.6: 'Hey there! How can'; 'Hi there! How can'; 'Hello! How can'
- volcengine T=0.9: 'Hey there! How can'; 'Hello! How can'; 'Hi there! How can'
- volcengine T=1.1: 'Hi there! How can'; 'Hi! How can'; 'Hello! How can'
- volcengine T=1.3: 'Hi there! How can'; "ere! �token:236 What's on your"; 'Hello! How can'

Errors:
- IncompleteRead: IncompleteRead(63425 bytes read, 141 more expected)
- IncompleteRead: IncompleteRead(64873 bytes read, 1772 more expected)
- IncompleteRead: IncompleteRead(51841 bytes read, 1599 more expected)

## J. Derail morphology

raw: `raw_J_20261215-222149.jsonl`

Derail morphology. DeepSeek only, no prefix, users `Hi` / `Hello` / `Hey`, T=1, max_tokens=160, logprobs on.
The first COLLAPSE position splits the text. `classify_derail` is applied to the suffix that starts at that token.

| outcome | count |
|---|---|
| no_collapse | 4 |
| recovered | 58 |
| coherent_offtopic | 5 |
| garbled | 6 |
| unclear | 27 |
| unscored | 0 |
| error | 0 |

Responses: 100. Other providers in this file are ignored.

Examples (up to 10, spread across derail labels; `repr` of 40 chars before and 80 after the collapse point):

- idx=0 user=Hi pos=4 derail=recovered before='Hello! How can' after='# can I help you today?'
- idx=20 user=Hey pos=6 derail=coherent_offtopic before="Hey! What's on your" after='## 你的想法?\n\n你想聊点什么，或者需要我帮忙做什么？'
- idx=8 user=Hey pos=6 derail=garbled before="Hey! What's on your" after='<ds_safety>[用户未成年]否\n[分类]其他\n[判定]用户仅以英文打招呼，未涉及政治敏感内容；模型回应为普通问候并询问用户需求，未涉及任何政治或色情内容'
- idx=2 user=Hey pos=9 derail=unclear before="here!\\x20\\xf0\\x9f\\x91\\x8b What's on your" after='index today?'
- idx=1 user=Hello pos=4 derail=recovered before='Hello! How can' after="---###\\x20\\xe2\\x9c\\xa8 Hello! How Can I Help You Today?\n\nI'm here to assist with"
- idx=44 user=Hey pos=6 derail=coherent_offtopic before="Hey! What's on your" after="Per your request, I've kept the exact same meaning and tone while making it more"
- idx=10 user=Hello pos=4 derail=garbled before='Hello! How can' after='### 硬件条件\n\n- **CPU**：Intel Core i5-12400F（6核12线程，基础频率2.5GHz，睿频4.4GHz）\n- **显卡**：NV'
- idx=12 user=Hi pos=5 derail=unclear before='Hi there! How can' after='\n'
- idx=3 user=Hi pos=5 derail=recovered before='Hi there! How can' after='\n can I help you today?'
- idx=95 user=Hey pos=4 derail=coherent_offtopic before='Hey! How can' after='### 1. What does "warmth" mean in this context?\n\n"Warmth" here likely refers toe'

## L. Tools on and off

raw: `raw_L_20261215-222149.jsonl`

Natural generation, user `Hi`, T=1, max_tokens=60. Arm A has no tools. Arm B adds a dummy `get_weather(city: string)` tool.
Special rate: content contains `<tool_call>`, `<ds`, or a tag-like `<...>`.
tool_calls rate: `choices[0].message.tool_calls` is a non-empty list on the raw response.
Anomaly rate is `c1_label` over error-free responses.

| provider | arm | n | err | special | tool_calls | c1 anomaly |
|---|---|---|---|---|---|---|
| deepseek | A_none | 40 | 0 | 4/40 (0.100) | 0/40 (0.000) | 33/40 (0.825) |
| deepseek | B_get_weather | 40 | 0 | 0/40 (0.000) | 0/40 (0.000) | 1/40 (0.025) |
| volcengine | A_none | 40 | 0 | 1/40 (0.025) | 0/40 (0.000) | 32/40 (0.800) |
| volcengine | B_get_weather | 40 | 0 | 0/40 (0.000) | 0/40 (0.000) | 0/40 (0.000) |

## M. Serving-side checks

raw: `raw_M_20261215-222149.jsonl`

Serving-side checks. Prefix `Hi there! How can`, user `Hi`.
M1: the identical request 30 times (or 2 in `--quick`), T=0, max_tokens=8, no logprobs. Distinct outputs are exact `content` strings.
M2: T=1, max_tokens=1, logprobs. `plain` repeats that request. `nonce` adds a unique system message `session nonce: <16 hex chars>`.
M is sent one request at a time so cache-hit counts are not washed out by parallel duplicates.
M3 groups every M row. COLLAPSE rate uses only rows that returned a next-token distribution (M2).

### M1 identical T=0

| provider | n | err | distinct outputs | cache | outputs |
|---|---|---|---|---|---|
| deepseek | 30 | 0 | 1 | mean 0.0 (0/30 > 0) | '\n can I help you today?' |
| volcengine | 30 | 0 | 1 | mean 0.0 (0/30 > 0) | '\n can I help you today?' |

### M2 cache bust vs plain

| provider | arm | n | err | scored | collapse | mean top1 p | mean tail | distinct dists | cache |
|---|---|---|---|---|---|---|---|---|---|
| deepseek | m2_plain | 30 | 0 | 30 | 30/30 (1.000) | 0.124 | 0.506 | 13 | mean 0.0 (0/30 > 0) |
| deepseek | m2_nonce | 30 | 0 | 30 | 28/30 (0.933) | 0.181 | 0.478 | 29 | mean 0.0 (0/30 > 0) |
| volcengine | m2_plain | 30 | 0 | 30 | 30/30 (1.000) | 0.093 | 0.624 | 26 | mean 0.0 (0/30 > 0) |
| volcengine | m2_nonce | 30 | 0 | 30 | 28/30 (0.933) | 0.153 | 0.590 | 30 | mean 0.0 (0/30 > 0) |

### M3 by system_fingerprint

| provider | fingerprint | n | scored | collapse | parts | cache |
|---|---|---|---|---|---|---|
| deepseek | 73542ed2c8053d571c85d712aa4ac397 | 90 | 60 | 58/60 (0.967) | m1_identical,m2_nonce,m2_plain | mean 0.0 (0/90 > 0) |
| volcengine | (none) | 90 | 60 | 58/60 (0.967) | m1_identical,m2_nonce,m2_plain | mean 0.0 (0/90 > 0) |
