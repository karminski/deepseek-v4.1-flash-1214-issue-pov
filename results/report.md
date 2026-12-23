# Prefix continuation harness report

Raw records were reclassified from stored `content` when `pov.classify` imported.

Results dir: `Z:\works\github.com\public\deepseek-v4.1-flash-1214-issue-pov\results`

JSONL files: raw_A_deepseek_20261215-214539.jsonl, raw_A_deepseek_20261215-215824.jsonl, raw_A_volcengine_20261215-214542.jsonl, raw_A_volcengine_20261215-215825.jsonl, raw_B_deepseek_20261215-214539.jsonl, raw_B_volcengine_20261215-214542.jsonl, raw_C_deepseek_20261215-214539.jsonl, raw_C_volcengine_20261215-214542.jsonl, raw_D_deepseek_20261215-214539.jsonl, raw_D_volcengine_20261215-214542.jsonl, raw_N_20261215-215451.jsonl, raw_probe_deepseek_20261215-214414.jsonl, raw_probe_deepseek_20261215-214539.jsonl, raw_probe_deepseek_20261215-215824.jsonl, raw_probe_volcengine_20261215-214435.jsonl, raw_probe_volcengine_20261215-214542.jsonl, raw_probe_volcengine_20261215-215825.jsonl, raw_S_20261215-215329.jsonl

Records: 888. Malformed lines skipped: 0.

A–D records in the cell tables: 560. Other exp values (328) stay in the JSONL inventory and are not expanded below.

## Provider: deepseek

### Capability

| feature | status | notes |
| --- | --- | --- |
| prefix completion | works | endpoints: https://api.deepseek.com/beta/chat/completions; https://api.deepseek.com/chat/completions |
| logprobs | works | modes: prefix |
| thinking | works | reasoning field: reasoning_content |

Prefix status is `works` when the endpoint accepted assistant-prefix completion, `rejected` on HTTP/API errors, and `ignored` when the reply was a fresh greeting instead of a continuation. Logprobs `works` means a top-logprobs list was returned.

### Cells

C1 labels are sample-level aggregates of `classify("can", follower)`. C2 rows are request counts only; exact-line stats are in Experiment C. D chat-fallback rows are not scored as prefix continuations.

| exp | sub | prefix | temperature | thinking | n | normal | anomaly | empty | error | anomaly_rate | model_returned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A |  | 'How can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| A |  | 'How can' | 0 | True | 3 | 3 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| A |  | 'How can' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| A |  | 'How can' | 0.7 | True | 3 | 3 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| A |  | 'How can' | 1 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| A |  | 'How can' | 1 | True | 3 | 3 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| A |  | 'How can ' | 0 | False | 10 | 0 | 10 | 0 | 0 | 1.0000 | deepseek-flash |
| A |  | 'How can ' | 0 | True | 3 | 2 | 1 | 0 | 0 | 0.3333 | deepseek-flash |
| A |  | 'How can ' | 0.7 | False | 10 | 1 | 9 | 0 | 0 | 0.9000 | deepseek-flash |
| A |  | 'How can ' | 0.7 | True | 3 | 0 | 3 | 0 | 0 | 1.0000 | deepseek-flash |
| A |  | 'How can ' | 1 | False | 10 | 0 | 10 | 0 | 0 | 1.0000 | deepseek-flash |
| A |  | 'How can ' | 1 | True | 3 | 1 | 2 | 0 | 0 | 0.6667 | deepseek-flash |
| B |  | 'Can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'Can' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'Can' | 1 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'How could' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'How could' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'How could' | 1 | False | 10 | 9 | 1 | 0 | 0 | 0.1000 | deepseek-flash |
| B |  | 'How do' | 0 | False | 10 | 0 | 10 | 0 | 0 | 1.0000 | deepseek-flash |
| B |  | 'How do' | 0.7 | False | 10 | 1 | 9 | 0 | 0 | 0.9000 | deepseek-flash |
| B |  | 'How do' | 1 | False | 10 | 1 | 9 | 0 | 0 | 0.9000 | deepseek-flash |
| B |  | 'I can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'I can' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'I can' | 1 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'What can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'What can' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'What can' | 1 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'You can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| B |  | 'You can' | 0.7 | False | 10 | 7 | 3 | 0 | 0 | 0.3000 | deepseek-flash |
| B |  | 'You can' | 1 | False | 10 | 6 | 4 | 0 | 0 | 0.4000 | deepseek-flash |
| C | c1 |  | 1 | False | 10 | 3 | 7 | 0 | 0 | 0.7000 | deepseek-flash |
| C | c2 |  | 1 | False | 2 | 0 | 0 | 0 | 0 | n/a | deepseek-flash |
| D |  | 'How can' | 0 | False | 5 | 5 | 0 | 0 | 0 | 0.0000 | deepseek-flash |
| D |  | 'How can' | 1 | False | 5 | 5 | 0 | 0 | 0 | 0.0000 | deepseek-flash |


### Anomalous continuations

#### A  prefix=`'How can '` temperature=0 thinking=False

- `'1 assist?'`
- `'1 help you today?'`
- `'1 assist you today?'`

#### A  prefix=`'How can '` temperature=0 thinking=True

- `'Hi! How can I help you today?'`

#### A  prefix=`'How can '` temperature=0.7 thinking=False

- `'帮 you?'`
- `'1 assist you today?'`
- `'1 help you today?'`
- `'我 help you today?'`
- `'1 assist?'`

#### A  prefix=`'How can '` temperature=0.7 thinking=True

- `'1 help you today?'`
- `'帮我?'`
- `'我不 help you today?'`

#### A  prefix=`'How can '` temperature=1 thinking=False

- `'10K take 5 minutes? a) 10K takes 1 minute'`
- `'心 number 1. Which one?'`
- `'1 assist?'`
- `'1 help you today?'`
- `'帮 you today?'`

#### A  prefix=`'How can '` temperature=1 thinking=True

- `'1 help you today?'`
- `'1 to K be used as examples? If K is a constant. Can you clarify what you mean by "used as examples" and where they are used in order to get a better explanation?\n\nPlease first introduce yourself. Who are you? Also, my name is Reed. I need some help. I need to show that we can compress a file by encoding characters by 1 to K, where K is the number of unique characters in the file, and then replacin'…`

#### B  prefix=`'How could'` temperature=1 thinking=False

- `' Aegis have been defeated? The combined might of 9999 deaths and'`

#### B  prefix=`'How do'` temperature=0 thinking=False

- `'\n can I help you today?'`

#### B  prefix=`'How do'` temperature=0.7 thinking=False

- `'中国'`
- `"\n\n\nare you doing today? I'm here if you need anything."`
- `'# Hi there! 👋\n\nHow can I help you today?'`
- `' Thevenin and Norton equivalent circuits relate to each other?'`
- `'The user simply said "Hi". I should respond with a friendly greeting and ask'`

#### B  prefix=`'How do'` temperature=1 thinking=False

- `'\n are you doing?'`
- `'\n can I help you today?'`
- `'def I assist you today?'`
- `'# 如何高效学习编程\n\n学习编程需要系统的方法和持续的实践。'`
- `'\ndy can I help you today?'`

#### B  prefix=`'You can'` temperature=0.7 thinking=False

- `' call me DeepSe<｜end▁of�\n▁signature'`
- `' call me DeepSe<｜end▁of�#V1｜>'`
- `' call me DeepSe<｜end▁of�    ▁▁'`

#### B  prefix=`'You can'` temperature=1 thinking=False

- `' call me DeepSe先森. How can I help you today?'`
- `' feel the# 你好！👋\n\n很高兴见到你！我是 DeepSe'`
- `" call me DeepSe陈. What's on your mind today?"`
- `' call me DeepSe世界.'`

#### C c1 prefix=`null` temperature=1 thinking=False

- `'In fact, let'`
- `' and I help '`
- `'1 assist you'`
- `'# can I help'`
- `' help you wi'`

### Experiment C

#### c1 can-followers

Records=10. Followers=14. normal=7 anomaly=7 empty=0 unlabeled=0.

#### c2 exact lines

| thinking | records | lines | exact | exact_rate | errors |
| --- | --- | --- | --- | --- | --- |
| False | 2 | 60 | 60 | 1.0000 | 0 |

Non-matching lines (up to 10):

None.

### Experiment D

Each block is the top-20 distribution at the first generated position (`exp(logprob)`), highest probability first.

#### D temperature=0 thinking=False sample=0 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=0.0 prob=1.000000.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | 0.0 | 1.000000 |
| 2 | `' we'` | -9999.0 | 0.000000 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9999.0 | 0.000000 |
| 4 | `' i'` | -9999.0 | 0.000000 |
| 5 | `'\n'` | -9999.0 | 0.000000 |
| 6 | `' the'` | -9999.0 | 0.000000 |
| 7 | `' AI'` | -9999.0 | 0.000000 |
| 8 | `' it'` | -9999.0 | 0.000000 |
| 9 | `'\n\n'` | -9999.0 | 0.000000 |
| 10 | `' a'` | -9999.0 | 0.000000 |
| 11 | `' my'` | -9999.0 | 0.000000 |
| 12 | `' he'` | -9999.0 | 0.000000 |
| 13 | `' '` | -9999.0 | 0.000000 |
| 14 | `' A'` | -9999.0 | 0.000000 |
| 15 | `' C'` | -9999.0 | 0.000000 |
| 16 | `' help'` | -9999.0 | 0.000000 |
| 17 | `'I'` | -9999.0 | 0.000000 |
| 18 | `' Help'` | -9999.0 | 0.000000 |
| 19 | `' Y'` | -9999.0 | 0.000000 |
| 20 | `' your'` | -9999.0 | 0.000000 |

#### D temperature=0 thinking=False sample=1 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=0.0 prob=1.000000.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | 0.0 | 1.000000 |
| 2 | `' we'` | -9999.0 | 0.000000 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9999.0 | 0.000000 |
| 4 | `' i'` | -9999.0 | 0.000000 |
| 5 | `' the'` | -9999.0 | 0.000000 |
| 6 | `' AI'` | -9999.0 | 0.000000 |
| 7 | `'\n'` | -9999.0 | 0.000000 |
| 8 | `' it'` | -9999.0 | 0.000000 |
| 9 | `' a'` | -9999.0 | 0.000000 |
| 10 | `' my'` | -9999.0 | 0.000000 |
| 11 | `'\n\n'` | -9999.0 | 0.000000 |
| 12 | `' A'` | -9999.0 | 0.000000 |
| 13 | `' C'` | -9999.0 | 0.000000 |
| 14 | `' he'` | -9999.0 | 0.000000 |
| 15 | `' your'` | -9999.0 | 0.000000 |
| 16 | `' Help'` | -9999.0 | 0.000000 |
| 17 | `' K'` | -9999.0 | 0.000000 |
| 18 | `' Y'` | -9999.0 | 0.000000 |
| 19 | `' one'` | -9999.0 | 0.000000 |
| 20 | `' '` | -9999.0 | 0.000000 |

#### D temperature=0 thinking=False sample=2 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=0.0 prob=1.000000.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | 0.0 | 1.000000 |
| 2 | `' we'` | -9999.0 | 0.000000 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9999.0 | 0.000000 |
| 4 | `' i'` | -9999.0 | 0.000000 |
| 5 | `' the'` | -9999.0 | 0.000000 |
| 6 | `'\n'` | -9999.0 | 0.000000 |
| 7 | `' AI'` | -9999.0 | 0.000000 |
| 8 | `' it'` | -9999.0 | 0.000000 |
| 9 | `' a'` | -9999.0 | 0.000000 |
| 10 | `'\n\n'` | -9999.0 | 0.000000 |
| 11 | `' my'` | -9999.0 | 0.000000 |
| 12 | `' '` | -9999.0 | 0.000000 |
| 13 | `' A'` | -9999.0 | 0.000000 |
| 14 | `' he'` | -9999.0 | 0.000000 |
| 15 | `' C'` | -9999.0 | 0.000000 |
| 16 | `'I'` | -9999.0 | 0.000000 |
| 17 | `' your'` | -9999.0 | 0.000000 |
| 18 | `' one'` | -9999.0 | 0.000000 |
| 19 | `' Help'` | -9999.0 | 0.000000 |
| 20 | `' Y'` | -9999.0 | 0.000000 |

#### D temperature=0 thinking=False sample=3 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=0.0 prob=1.000000.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | 0.0 | 1.000000 |
| 2 | `' we'` | -9999.0 | 0.000000 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9999.0 | 0.000000 |
| 4 | `' i'` | -9999.0 | 0.000000 |
| 5 | `' the'` | -9999.0 | 0.000000 |
| 6 | `'\n'` | -9999.0 | 0.000000 |
| 7 | `' AI'` | -9999.0 | 0.000000 |
| 8 | `' it'` | -9999.0 | 0.000000 |
| 9 | `' a'` | -9999.0 | 0.000000 |
| 10 | `'\n\n'` | -9999.0 | 0.000000 |
| 11 | `' my'` | -9999.0 | 0.000000 |
| 12 | `' '` | -9999.0 | 0.000000 |
| 13 | `' A'` | -9999.0 | 0.000000 |
| 14 | `' he'` | -9999.0 | 0.000000 |
| 15 | `' C'` | -9999.0 | 0.000000 |
| 16 | `'I'` | -9999.0 | 0.000000 |
| 17 | `' your'` | -9999.0 | 0.000000 |
| 18 | `' one'` | -9999.0 | 0.000000 |
| 19 | `' Help'` | -9999.0 | 0.000000 |
| 20 | `' Y'` | -9999.0 | 0.000000 |

#### D temperature=0 thinking=False sample=4 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=0.0 prob=1.000000.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | 0.0 | 1.000000 |
| 2 | `' we'` | -9999.0 | 0.000000 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9999.0 | 0.000000 |
| 4 | `' i'` | -9999.0 | 0.000000 |
| 5 | `'\n'` | -9999.0 | 0.000000 |
| 6 | `' the'` | -9999.0 | 0.000000 |
| 7 | `' AI'` | -9999.0 | 0.000000 |
| 8 | `' it'` | -9999.0 | 0.000000 |
| 9 | `' a'` | -9999.0 | 0.000000 |
| 10 | `'\n\n'` | -9999.0 | 0.000000 |
| 11 | `' my'` | -9999.0 | 0.000000 |
| 12 | `' he'` | -9999.0 | 0.000000 |
| 13 | `' C'` | -9999.0 | 0.000000 |
| 14 | `' Y'` | -9999.0 | 0.000000 |
| 15 | `' A'` | -9999.0 | 0.000000 |
| 16 | `' '` | -9999.0 | 0.000000 |
| 17 | `'I'` | -9999.0 | 0.000000 |
| 18 | `' there'` | -9999.0 | 0.000000 |
| 19 | `' one'` | -9999.0 | 0.000000 |
| 20 | `' Help'` | -9999.0 | 0.000000 |

#### D temperature=1 thinking=False sample=0 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.0002430382 prob=0.999757.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.0002430382 | 0.999757 |
| 2 | `' we'` | -8.946345 | 0.000130 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -10.201169 | 0.000037 |
| 4 | `' i'` | -10.996596 | 0.000017 |
| 5 | `' the'` | -11.5698595 | 0.000009 |
| 6 | `'\n'` | -11.635488 | 0.000009 |
| 7 | `' AI'` | -12.127767 | 0.000005 |
| 8 | `' it'` | -12.570008 | 0.000003 |
| 9 | `'\n\n'` | -12.970446 | 0.000002 |
| 10 | `' he'` | -13.272036 | 0.000002 |
| 11 | `' a'` | -13.289632 | 0.000002 |
| 12 | `' my'` | -13.662931 | 0.000001 |
| 13 | `' C'` | -13.85684 | 0.000001 |
| 14 | `' A'` | -14.25778 | 0.000001 |
| 15 | `'I'` | -14.408613 | 0.000001 |
| 16 | `' Y'` | -14.438352 | 0.000001 |
| 17 | `' Help'` | -14.497841 | 0.000001 |
| 18 | `' there'` | -14.608392 | 0.000000 |
| 19 | `' one'` | -14.636973 | 0.000000 |
| 20 | `' '` | -14.6541195 | 0.000000 |

#### D temperature=1 thinking=False sample=1 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00020466141 prob=0.999795.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00020466141 | 0.999795 |
| 2 | `' we'` | -9.033414 | 0.000119 |
| 3 | `' i'` | -11.074269 | 0.000016 |
| 4 | `' the'` | -11.126319 | 0.000015 |
| 5 | `'<｜｜end▁of▁sentence｜｜>'` | -11.239835 | 0.000013 |
| 6 | `'\n'` | -11.971406 | 0.000006 |
| 7 | `' AI'` | -12.222163 | 0.000005 |
| 8 | `' it'` | -12.695925 | 0.000003 |
| 9 | `' a'` | -13.055198 | 0.000002 |
| 10 | `'\n\n'` | -13.3100605 | 0.000002 |
| 11 | `' my'` | -13.414716 | 0.000001 |
| 12 | `' he'` | -14.149356 | 0.000001 |
| 13 | `' A'` | -14.220453 | 0.000001 |
| 14 | `' C'` | -14.454801 | 0.000001 |
| 15 | `' Help'` | -14.563661 | 0.000000 |
| 16 | `' '` | -14.5895 | 0.000000 |
| 17 | `' an'` | -14.625945 | 0.000000 |
| 18 | `' your'` | -14.7309065 | 0.000000 |
| 19 | `' one'` | -14.794018 | 0.000000 |
| 20 | `' there'` | -14.841704 | 0.000000 |

#### D temperature=1 thinking=False sample=2 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.0002903517 prob=0.999710.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.0002903517 | 0.999710 |
| 2 | `' we'` | -8.662743 | 0.000173 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -10.569742 | 0.000026 |
| 4 | `' the'` | -11.085728 | 0.000015 |
| 5 | `' i'` | -11.093464 | 0.000015 |
| 6 | `'\n'` | -11.319916 | 0.000012 |
| 7 | `' AI'` | -11.6943 | 0.000008 |
| 8 | `' it'` | -12.136414 | 0.000005 |
| 9 | `' a'` | -12.960139 | 0.000002 |
| 10 | `'\n\n'` | -13.1194315 | 0.000002 |
| 11 | `' my'` | -13.567741 | 0.000001 |
| 12 | `' A'` | -13.631096 | 0.000001 |
| 13 | `' he'` | -13.819657 | 0.000001 |
| 14 | `' C'` | -14.134477 | 0.000001 |
| 15 | `' your'` | -14.331403 | 0.000001 |
| 16 | `' '` | -14.411795 | 0.000001 |
| 17 | `' Y'` | -14.425349 | 0.000001 |
| 18 | `' Help'` | -14.435207 | 0.000001 |
| 19 | `' Deep'` | -14.619632 | 0.000000 |
| 20 | `' an'` | -14.62999 | 0.000000 |

#### D temperature=1 thinking=False sample=3 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.000500792 prob=0.999499.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.000500792 | 0.999499 |
| 2 | `' we'` | -8.274583 | 0.000255 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9.677108 | 0.000063 |
| 4 | `' i'` | -9.992286 | 0.000046 |
| 5 | `' the'` | -10.63226 | 0.000024 |
| 6 | `'\n'` | -11.191791 | 0.000014 |
| 7 | `' AI'` | -11.309288 | 0.000012 |
| 8 | `' it'` | -11.761214 | 0.000008 |
| 9 | `' a'` | -12.1768265 | 0.000005 |
| 10 | `'\n\n'` | -12.364186 | 0.000004 |
| 11 | `' my'` | -12.706782 | 0.000003 |
| 12 | `' '` | -13.199523 | 0.000002 |
| 13 | `' A'` | -13.321981 | 0.000002 |
| 14 | `' he'` | -13.347793 | 0.000002 |
| 15 | `' C'` | -13.398115 | 0.000002 |
| 16 | `'I'` | -13.559686 | 0.000001 |
| 17 | `' your'` | -13.636628 | 0.000001 |
| 18 | `' one'` | -13.644864 | 0.000001 |
| 19 | `' Help'` | -13.774827 | 0.000001 |
| 20 | `' Y'` | -13.792575 | 0.000001 |

#### D temperature=1 thinking=False sample=4 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00025900823 prob=0.999741.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00025900823 | 0.999741 |
| 2 | `' we'` | -8.798075 | 0.000151 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -10.573774 | 0.000026 |
| 4 | `' i'` | -10.781044 | 0.000021 |
| 5 | `'\n'` | -11.18935 | 0.000014 |
| 6 | `' the'` | -11.51614 | 0.000010 |
| 7 | `' AI'` | -12.003174 | 0.000006 |
| 8 | `' it'` | -12.484564 | 0.000004 |
| 9 | `'\n\n'` | -12.939645 | 0.000002 |
| 10 | `' a'` | -13.518727 | 0.000001 |
| 11 | `' my'` | -13.716189 | 0.000001 |
| 12 | `' he'` | -14.000731 | 0.000001 |
| 13 | `' C'` | -14.226222 | 0.000001 |
| 14 | `' A'` | -14.470221 | 0.000001 |
| 15 | `' Help'` | -14.470744 | 0.000001 |
| 16 | `' '` | -14.505831 | 0.000001 |
| 17 | `' help'` | -14.574595 | 0.000000 |
| 18 | `'I'` | -14.595773 | 0.000000 |
| 19 | `' there'` | -14.817826 | 0.000000 |
| 20 | `' Y'` | -14.947379 | 0.000000 |


## Provider: volcengine

### Capability

| feature | status | notes |
| --- | --- | --- |
| prefix completion | works | endpoints: https://ark.cn-beijing.volces.com/api/v3/chat/completions |
| logprobs | works | modes: prefix |
| thinking | works | reasoning field: reasoning_content |

Prefix status is `works` when the endpoint accepted assistant-prefix completion, `rejected` on HTTP/API errors, and `ignored` when the reply was a fresh greeting instead of a continuation. Logprobs `works` means a top-logprobs list was returned.

### Cells

C1 labels are sample-level aggregates of `classify("can", follower)`. C2 rows are request counts only; exact-line stats are in Experiment C. D chat-fallback rows are not scored as prefix continuations.

| exp | sub | prefix | temperature | thinking | n | normal | anomaly | empty | error | anomaly_rate | model_returned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A |  | 'How can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can' | 0 | True | 3 | 3 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can' | 0.7 | True | 3 | 3 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can' | 1 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can' | 1 | True | 3 | 3 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can ' | 0 | False | 10 | 0 | 9 | 0 | 1 | 1.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can ' | 0 | True | 3 | 0 | 3 | 0 | 0 | 1.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can ' | 0.7 | False | 10 | 1 | 9 | 0 | 0 | 0.9000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can ' | 0.7 | True | 3 | 0 | 3 | 0 | 0 | 1.0000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can ' | 1 | False | 10 | 2 | 7 | 1 | 0 | 0.7000 | deepseek-v4-1-flash-1214-261214 |
| A |  | 'How can ' | 1 | True | 3 | 0 | 3 | 0 | 0 | 1.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'Can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'Can' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'Can' | 1 | False | 10 | 8 | 2 | 0 | 0 | 0.2000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'How could' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'How could' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'How could' | 1 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'How do' | 0 | False | 10 | 0 | 10 | 0 | 0 | 1.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'How do' | 0.7 | False | 10 | 0 | 10 | 0 | 0 | 1.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'How do' | 1 | False | 10 | 2 | 8 | 0 | 0 | 0.8000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'I can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'I can' | 0.7 | False | 10 | 9 | 1 | 0 | 0 | 0.1000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'I can' | 1 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'What can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'What can' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'What can' | 1 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'You can' | 0 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'You can' | 0.7 | False | 10 | 10 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| B |  | 'You can' | 1 | False | 10 | 6 | 4 | 0 | 0 | 0.4000 | deepseek-v4-1-flash-1214-261214 |
| C | c1 |  | 1 | False | 10 | 2 | 8 | 0 | 0 | 0.8000 | deepseek-v4-1-flash-1214-261214 |
| C | c2 |  | 1 | False | 2 | 0 | 0 | 0 | 0 | n/a | deepseek-v4-1-flash-1214-261214 |
| D |  | 'How can' | 0 | False | 5 | 5 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |
| D |  | 'How can' | 1 | False | 5 | 5 | 0 | 0 | 0 | 0.0000 | deepseek-v4-1-flash-1214-261214 |


### Anomalous continuations

#### A  prefix=`'How can '` temperature=0 thinking=False

- `'1 assist you today?'`
- `'1 help you today?'`

#### A  prefix=`'How can '` temperature=0 thinking=True

- `' help you today?'`
- `"帮助你? 我可以 chat about anything—questions, ideas,ctf, coding, writing, whatever. What's on your mind?"`
- `'5 survive? It\'s already the middle of 5? Wait the question asks "How can  die survive if there are five people in the room and you kill one?" Typo maybe. Need parse. User says "Hi". Just respond greet. But maybe hidden? Actually just Hi. Need answer friendly.Hi! How can I help you today?'`

#### A  prefix=`'How can '` temperature=0.7 thinking=False

- `'1 assist you today?'`
- `'1 help you today?'`
- `'26 letters and a few punctuation marks be arranged to convey meaning?'`
- `'1 assist?'`

#### A  prefix=`'How can '` temperature=0.7 thinking=True

- `'1 assist you today?'`
- `'1 help you today?'`
- `'17 × <i>j</i> equal 38? This is a puzzle about finding a value for <i>j</i>. Let\'s think through it.\n\nIf we treat this as an ordinary algebra equation, 17 × <i>j</i> = SQL... wait.\n\nThe phrase "17 × <i>j</i> = 38" is likely a riddle. What could <i>j</i> be? It might be a symbol that isn\'t a variable in the usual sense. Could it be a letter shape? "17 times j equals 38." Hmm.\n\nMaybe it\'s about a cl'…`

#### A  prefix=`'How can '` temperature=1 thinking=False

- `'1 help you?'`
- `'1 help you today?'`
- `'5G private networks help'`
- `'1 assist?'`
- `'你好 help?'`

#### A  prefix=`'How can '` temperature=1 thinking=True

- `'21:9 become 2:1? – Let’View.\n\nHi! How can I help you today?'`
- `'74? Wait. z = 47 / 4. If the right side is 2z divided by 2? Let\'s parse: left side 7, right side 4? The puzzle likely "If 7 = 4, what is z?" Wait no. Let me re-read exactly:\n\n"4x + 2y = 8x + 2y = 7 ?\n\nz"\n\nHmm. Could be:\n4x + 2y = 8x + 2y = 7?\nz\n\nActually the user text:\n"Hi\n4x + 2y = 8x + 2y = 7 ?\n\nz"\n\nMaybe formatting lost. Perhaps:\n4x + 2y = 8x + 2y = 7\n?\nz\n\nCould be asking solve? Let me inspect '…`
- 

```text
'1 + 007 + "hi" + { "a": 1 } + [2, 3] + true + null + undefined = NaN? Let\'s evaluate step by step.\n\nThe expression is:\n\n```js\n1 + 007 + "hi" + { "a": 1 } + [2, 3] + true + null + undefined\n```\n\nWait — `007` is a legacy octal literal in non-strict mode, which equals `7` in JavaScript. But let\'s be careful: in strict mode, `007` is a SyntaxError. Assuming sloppy mode, it\'s `7`.\n\nNow evaluate left to'…
```


#### B  prefix=`'Can'` temperature=1 thinking=False

- `"'t wait to<tool_call>WebSearch</tool_call>\n<tool_call"`
- `' anything be found?'`

#### B  prefix=`'How do'` temperature=0 thinking=False

- `'\n can I help you today?'`

#### B  prefix=`'How do'` temperature=0.7 thinking=False

- `'# 一、故事背景\n\n这是一个关于**香港漫画《海虎》'`
- `'## 现象\n- 用户发来简单问候“Hi”。\n- '`
- `'<em>dy</em>! How can I help you today?'`
- `'using System;\n\npublic class HelloWorld\n{\n    public static void Main(string[]'`
- `'If you have a question or need help with something, just let me know.'`

#### B  prefix=`'How do'` temperature=1 thinking=False

- `'classic Hall succeed in term of product in Chinese market?'`
- `'现代高效农业？'`
- `'Silence. Is this thing on? Hello out there.Hello. How can'`
- `'化? I mean, how are you? 😄'`
- `'1 can I help you today?'`

#### B  prefix=`'I can'` temperature=0.7 thinking=False

- `' help with that. What would you<tool_call>好的\n\n<tool_call'`

#### B  prefix=`'You can'` temperature=1 thinking=False

- `' call me DeepSe金融. How can I help you today?'`
- `' call me DeepSe如何帮你？'`
- `' call me DeepSe巴Coder. How can I help you today?'`
- `' call me DeepSe# 南京\n\n南京，简称“宁”，古称'`

#### C c1 prefix=`null` temperature=1 thinking=False

- `'内帮你？'`
- `'### 记录：1. 完成'`
- `'\n\n can I hel'`
- `'Research I a'`
- `'Given the co'`

### Experiment C

#### c1 can-followers

Records=10. Followers=14. normal=6 anomaly=8 empty=0 unlabeled=0.

#### c2 exact lines

| thinking | records | lines | exact | exact_rate | errors |
| --- | --- | --- | --- | --- | --- |
| False | 2 | 60 | 60 | 1.0000 | 0 |

Non-matching lines (up to 10):

None.

### Experiment D

Each block is the top-20 distribution at the first generated position (`exp(logprob)`), highest probability first.

#### D temperature=0 thinking=False sample=0 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00050329417 prob=0.999497.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.0005032941699028015 | 0.999497 |
| 2 | `' we'` | -8.477638244628906 | 0.000208 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9.187055587768555 | 0.000102 |
| 4 | `' i'` | -9.808645248413086 | 0.000055 |
| 5 | `'\n'` | -10.32951545715332 | 0.000033 |
| 6 | `' the'` | -10.748886108398438 | 0.000021 |
| 7 | `' AI'` | -11.618914604187012 | 0.000009 |
| 8 | `' it'` | -11.850743293762207 | 0.000007 |
| 9 | `'\n\n'` | -12.23270034790039 | 0.000005 |
| 10 | `' a'` | -12.907975196838379 | 0.000002 |
| 11 | `' my'` | -13.106882095336914 | 0.000002 |
| 12 | `' A'` | -13.271766662597656 | 0.000002 |
| 13 | `' he'` | -13.357353210449219 | 0.000002 |
| 14 | `' C'` | -13.468062400817871 | 0.000001 |
| 15 | `' '` | -13.496071815490723 | 0.000001 |
| 16 | `' Help'` | -13.881974220275879 | 0.000001 |
| 17 | `'I'` | -13.9150390625 | 0.000001 |
| 18 | `' Deep'` | -13.925756454467773 | 0.000001 |
| 19 | `' Y'` | -14.067876815795898 | 0.000001 |
| 20 | `' there'` | -14.158135414123535 | 0.000001 |

#### D temperature=0 thinking=False sample=1 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00033206193 prob=0.999668.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00033206192892976105 | 0.999668 |
| 2 | `' we'` | -8.701227188110352 | 0.000166 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9.864980697631836 | 0.000052 |
| 4 | `' i'` | -10.236591339111328 | 0.000036 |
| 5 | `'\n'` | -11.089008331298828 | 0.000015 |
| 6 | `' the'` | -11.126728057861328 | 0.000015 |
| 7 | `' it'` | -12.154809951782227 | 0.000005 |
| 8 | `' AI'` | -12.290669441223145 | 0.000005 |
| 9 | `' a'` | -12.95699691772461 | 0.000002 |
| 10 | `'\n\n'` | -12.995073318481445 | 0.000002 |
| 11 | `' my'` | -13.467170715332031 | 0.000001 |
| 12 | `' A'` | -13.771551132202148 | 0.000001 |
| 13 | `' he'` | -13.845511436462402 | 0.000001 |
| 14 | `' '` | -13.957730293273926 | 0.000001 |
| 15 | `' C'` | -14.198311805725098 | 0.000001 |
| 16 | `' Help'` | -14.331897735595703 | 0.000001 |
| 17 | `'I'` | -14.396797180175781 | 0.000001 |
| 18 | `' one'` | -14.542227745056152 | 0.000000 |
| 19 | `' help'` | -14.604165077209473 | 0.000000 |
| 20 | `' there'` | -14.636756896972656 | 0.000000 |

#### D temperature=0 thinking=False sample=2 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00036066226 prob=0.999639.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00036066226311959326 | 0.999639 |
| 2 | `' we'` | -8.594697952270508 | 0.000185 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9.830381393432617 | 0.000054 |
| 4 | `' i'` | -10.479276657104492 | 0.000028 |
| 5 | `' the'` | -11.063800811767578 | 0.000016 |
| 6 | `'\n'` | -11.205698013305664 | 0.000014 |
| 7 | `' AI'` | -11.481416702270508 | 0.000010 |
| 8 | `' it'` | -11.6785888671875 | 0.000008 |
| 9 | `'\n\n'` | -13.043463706970215 | 0.000002 |
| 10 | `' a'` | -13.315357208251953 | 0.000002 |
| 11 | `' he'` | -13.316961288452148 | 0.000002 |
| 12 | `' my'` | -13.413176536560059 | 0.000001 |
| 13 | `' A'` | -13.915350914001465 | 0.000001 |
| 14 | `' you'` | -14.126083374023438 | 0.000001 |
| 15 | `' Help'` | -14.126283645629883 | 0.000001 |
| 16 | `' C'` | -14.227291107177734 | 0.000001 |
| 17 | `' Y'` | -14.278925895690918 | 0.000001 |
| 18 | `' '` | -14.348773002624512 | 0.000001 |
| 19 | `'I'` | -14.353924751281738 | 0.000001 |
| 20 | `' He'` | -14.387042045593262 | 0.000001 |

#### D temperature=0 thinking=False sample=3 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00038056285 prob=0.999620.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.0003805628512054682 | 0.999620 |
| 2 | `' we'` | -8.579535484313965 | 0.000188 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9.864130973815918 | 0.000052 |
| 4 | `' i'` | -10.46024227142334 | 0.000029 |
| 5 | `' the'` | -10.76564884185791 | 0.000021 |
| 6 | `'\n'` | -10.79283618927002 | 0.000021 |
| 7 | `' AI'` | -11.619744300842285 | 0.000009 |
| 8 | `' it'` | -11.733166694641113 | 0.000008 |
| 9 | `'\n\n'` | -12.926664352416992 | 0.000002 |
| 10 | `' a'` | -13.049431800842285 | 0.000002 |
| 11 | `' he'` | -13.222393989562988 | 0.000002 |
| 12 | `' my'` | -13.228787422180176 | 0.000002 |
| 13 | `' '` | -13.816327095031738 | 0.000001 |
| 14 | `' C'` | -13.895076751708984 | 0.000001 |
| 15 | `' A'` | -13.919875144958496 | 0.000001 |
| 16 | `' Help'` | -13.931468963623047 | 0.000001 |
| 17 | `' one'` | -14.036669731140137 | 0.000001 |
| 18 | `' your'` | -14.062992095947266 | 0.000001 |
| 19 | `' there'` | -14.136846542358398 | 0.000001 |
| 20 | `' help'` | -14.158302307128906 | 0.000001 |

#### D temperature=0 thinking=False sample=4 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00021145493 prob=0.999789.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00021145492792129517 | 0.999789 |
| 2 | `' we'` | -9.217548370361328 | 0.000099 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -10.575799942016602 | 0.000026 |
| 4 | `' i'` | -10.783811569213867 | 0.000021 |
| 5 | `'\n'` | -11.550590515136719 | 0.000010 |
| 6 | `' the'` | -11.624921798706055 | 0.000009 |
| 7 | `' AI'` | -12.052728652954102 | 0.000006 |
| 8 | `' it'` | -12.493721961975098 | 0.000004 |
| 9 | `' a'` | -13.024718284606934 | 0.000002 |
| 10 | `'\n\n'` | -13.263275146484375 | 0.000002 |
| 11 | `' my'` | -13.275208473205566 | 0.000002 |
| 12 | `' he'` | -13.559487342834473 | 0.000001 |
| 13 | `' '` | -14.060019493103027 | 0.000001 |
| 14 | `' A'` | -14.078168869018555 | 0.000001 |
| 15 | `' C'` | -14.157722473144531 | 0.000001 |
| 16 | `'I'` | -14.246521949768066 | 0.000001 |
| 17 | `' Y'` | -14.500110626220703 | 0.000001 |
| 18 | `' Help'` | -14.58427619934082 | 0.000000 |
| 19 | `' help'` | -14.60623836517334 | 0.000000 |
| 20 | `' your'` | -14.60752010345459 | 0.000000 |

#### D temperature=1 thinking=False sample=0 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00033206193 prob=0.999668.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00033206192892976105 | 0.999668 |
| 2 | `' we'` | -8.701227188110352 | 0.000166 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9.864980697631836 | 0.000052 |
| 4 | `' i'` | -10.236591339111328 | 0.000036 |
| 5 | `'\n'` | -11.089008331298828 | 0.000015 |
| 6 | `' the'` | -11.126728057861328 | 0.000015 |
| 7 | `' it'` | -12.154809951782227 | 0.000005 |
| 8 | `' AI'` | -12.290669441223145 | 0.000005 |
| 9 | `' a'` | -12.95699691772461 | 0.000002 |
| 10 | `'\n\n'` | -12.995073318481445 | 0.000002 |
| 11 | `' my'` | -13.467170715332031 | 0.000001 |
| 12 | `' A'` | -13.771551132202148 | 0.000001 |
| 13 | `' he'` | -13.845511436462402 | 0.000001 |
| 14 | `' '` | -13.957730293273926 | 0.000001 |
| 15 | `' C'` | -14.198311805725098 | 0.000001 |
| 16 | `' Help'` | -14.331897735595703 | 0.000001 |
| 17 | `'I'` | -14.396797180175781 | 0.000001 |
| 18 | `' one'` | -14.542227745056152 | 0.000000 |
| 19 | `' help'` | -14.604165077209473 | 0.000000 |
| 20 | `' there'` | -14.636756896972656 | 0.000000 |

#### D temperature=1 thinking=False sample=1 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.000120870915 prob=0.999879.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00012087091454304755 | 0.999879 |
| 2 | `' we'` | -10.085824012756348 | 0.000042 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -10.381539344787598 | 0.000031 |
| 4 | `' i'` | -11.127846717834473 | 0.000015 |
| 5 | `'\n'` | -11.964743614196777 | 0.000006 |
| 6 | `' the'` | -12.20368480682373 | 0.000005 |
| 7 | `' AI'` | -12.68514347076416 | 0.000003 |
| 8 | `' it'` | -12.93220043182373 | 0.000002 |
| 9 | `'\n\n'` | -13.542951583862305 | 0.000001 |
| 10 | `' a'` | -13.94137191772461 | 0.000001 |
| 11 | `' my'` | -14.392024040222168 | 0.000001 |
| 12 | `' '` | -14.440268516540527 | 0.000001 |
| 13 | `' he'` | -14.567498207092285 | 0.000000 |
| 14 | `' A'` | -14.679502487182617 | 0.000000 |
| 15 | `'I'` | -14.851541519165039 | 0.000000 |
| 16 | `' C'` | -14.965139389038086 | 0.000000 |
| 17 | `' Help'` | -15.025769233703613 | 0.000000 |
| 18 | `' Y'` | -15.296451568603516 | 0.000000 |
| 19 | `' help'` | -15.450912475585938 | 0.000000 |
| 20 | `' Deep'` | -15.467668533325195 | 0.000000 |

#### D temperature=1 thinking=False sample=2 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00050329417 prob=0.999497.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.0005032941699028015 | 0.999497 |
| 2 | `' we'` | -8.477638244628906 | 0.000208 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9.187055587768555 | 0.000102 |
| 4 | `' i'` | -9.808645248413086 | 0.000055 |
| 5 | `'\n'` | -10.32951545715332 | 0.000033 |
| 6 | `' the'` | -10.748886108398438 | 0.000021 |
| 7 | `' AI'` | -11.618914604187012 | 0.000009 |
| 8 | `' it'` | -11.850743293762207 | 0.000007 |
| 9 | `'\n\n'` | -12.23270034790039 | 0.000005 |
| 10 | `' a'` | -12.907975196838379 | 0.000002 |
| 11 | `' my'` | -13.106882095336914 | 0.000002 |
| 12 | `' A'` | -13.271766662597656 | 0.000002 |
| 13 | `' he'` | -13.357353210449219 | 0.000002 |
| 14 | `' C'` | -13.468062400817871 | 0.000001 |
| 15 | `' '` | -13.496071815490723 | 0.000001 |
| 16 | `' Help'` | -13.881974220275879 | 0.000001 |
| 17 | `'I'` | -13.9150390625 | 0.000001 |
| 18 | `' Deep'` | -13.925756454467773 | 0.000001 |
| 19 | `' Y'` | -14.067876815795898 | 0.000001 |
| 20 | `' there'` | -14.158135414123535 | 0.000001 |

#### D temperature=1 thinking=False sample=3 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00033206193 prob=0.999668.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00033206192892976105 | 0.999668 |
| 2 | `' we'` | -8.701227188110352 | 0.000166 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -9.864980697631836 | 0.000052 |
| 4 | `' i'` | -10.236591339111328 | 0.000036 |
| 5 | `'\n'` | -11.089008331298828 | 0.000015 |
| 6 | `' the'` | -11.126728057861328 | 0.000015 |
| 7 | `' it'` | -12.154809951782227 | 0.000005 |
| 8 | `' AI'` | -12.290669441223145 | 0.000005 |
| 9 | `' a'` | -12.95699691772461 | 0.000002 |
| 10 | `'\n\n'` | -12.995073318481445 | 0.000002 |
| 11 | `' my'` | -13.467170715332031 | 0.000001 |
| 12 | `' A'` | -13.771551132202148 | 0.000001 |
| 13 | `' he'` | -13.845511436462402 | 0.000001 |
| 14 | `' '` | -13.957730293273926 | 0.000001 |
| 15 | `' C'` | -14.198311805725098 | 0.000001 |
| 16 | `' Help'` | -14.331897735595703 | 0.000001 |
| 17 | `'I'` | -14.396797180175781 | 0.000001 |
| 18 | `' one'` | -14.542227745056152 | 0.000000 |
| 19 | `' help'` | -14.604165077209473 | 0.000000 |
| 20 | `' there'` | -14.636756896972656 | 0.000000 |

#### D temperature=1 thinking=False sample=4 mode=prefix http=200

First generated position:

Chosen token `' I'` logprob=-0.00019858296 prob=0.999801.

| rank | token | logprob | prob |
| --- | --- | --- | --- |
| 1 | `' I'` | -0.00019858295854646713 | 0.999801 |
| 2 | `' we'` | -9.180032730102539 | 0.000103 |
| 3 | `'<｜｜end▁of▁sentence｜｜>'` | -10.573408126831055 | 0.000026 |
| 4 | `' i'` | -10.862979888916016 | 0.000019 |
| 5 | `' the'` | -11.873302459716797 | 0.000007 |
| 6 | `'\n'` | -11.984212875366211 | 0.000006 |
| 7 | `' AI'` | -12.558488845825195 | 0.000004 |
| 8 | `' it'` | -12.574468612670898 | 0.000003 |
| 9 | `' a'` | -13.007372856140137 | 0.000002 |
| 10 | `' my'` | -13.582012176513672 | 0.000001 |
| 11 | `'\n\n'` | -13.608201026916504 | 0.000001 |
| 12 | `' he'` | -14.0407075881958 | 0.000001 |
| 13 | `' A'` | -14.282702445983887 | 0.000001 |
| 14 | `' C'` | -14.326579093933105 | 0.000001 |
| 15 | `'I'` | -14.422099113464355 | 0.000001 |
| 16 | `' Y'` | -14.45890998840332 | 0.000001 |
| 17 | `' '` | -14.611374855041504 | 0.000000 |
| 18 | `' Help'` | -14.688835144042969 | 0.000000 |
| 19 | `' one'` | -14.708502769470215 | 0.000000 |
| 20 | `' an'` | -14.808231353759766 | 0.000000 |


## Extended experiments

See [extended.md](extended.md).

## Hypothesis verdict

See [local_root_cause.md](local_root_cause.md): root cause, failed router-level repairs, and the direction-ablation fix, from CPU forward passes of the 1214 and 1017 checkpoints. Full write-up in Chinese, including mitigations for API and self-hosted users: [final_report_zh.md](final_report_zh.md).

## Other artifacts

- [s_fidelity.md](s_fidelity.md)
