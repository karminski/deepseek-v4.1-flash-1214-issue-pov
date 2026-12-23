# Experiment S: sampling fidelity

raw: `raw_S_20261215-215329.jsonl`

| provider | setting | responses | tokens | picks outside top-20 (obs / expected) | picks with logprob < -9.0 (obs / expected upper bound) | outside nucleus | non-top1 picks |
|---|---|---|---|---|---|---|---|
| deepseek | T0.3 | 10 | 113 | 0 / 0.00 | 0 / 0.00 | 0 | 1 |
| deepseek | T1 | 10 | 112 | 3 / 2.45 | 0 / 2.47 | 0 | 11 |
| deepseek | T1_p0.5 | 10 | 111 | 3 / 2.71 | 0 / 2.72 | 4 | 9 |

## Low-probability / out-of-nucleus picks

- deepseek T1_p0.5 user='Hi' prefix=None pos=5: ...'Hi there! How can' + **' This'** (lp=-6.74, top1='\n' -2.07, tail=5.0e-01)
- deepseek T1_p0.5 user='你好' prefix=None pos=2: ...'你好！' + **'有什么'** (lp=-2.55, top1='很高兴' -0.39, tail=9.5e-04)
- deepseek T1_p0.5 user='Hello' prefix=None pos=5: ...'Hello! How can[' + **'time'** (lp=-5.45, top1='1' -0.89, tail=2.9e-01)
- deepseek T1_p0.5 user='Hello' prefix=None pos=5: ...'Hello! How can<' + **'code'** (lp=-7.58, top1='ds' -0.80, tail=1.4e-01)
