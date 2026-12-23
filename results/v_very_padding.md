# Experiment V: repeated 'very' padding in the system prompt

## deepseek

1.00 tokens per `very`; V270 uses N=270. Prompt tokens: {'E_short': 12, 'V6': 18, 'V270': 282, 'D_neutral': 258}

| arm | n | opening derail | 95% CI | 'Hi'/'Hello'/'Hey' derail | mean completion tok | talks about the prompt |
|---|---|---|---|---|---|---|
| E_short | 96 | 37/96 (0.385) | [0.294, 0.485] | 21/36 | 42.2 | 0 |
| V6 | 96 | 34/96 (0.354) | [0.266, 0.454] | 22/36 | 45.1 | 2 |
| V270 | 96 | 3/96 (0.031) | [0.011, 0.088] | 2/36 | 36.7 | 2 |
| D_neutral | 96 | 0/96 (0.000) | [0.000, 0.038] | 0/36 | 30.3 | 0 |

Derailed examples:

- E_short ('Hi', junk@14): 'Hello! How can# can I help you today?'
- E_short ('Hi', junk@17): 'Hi there! How can# can I help you today?'
- E_short ('Hi', junk@14): 'Hello! How can<?xml version="1.0" encoding="UTF-8"?>\n<Err>Your request was blocked by our moderation'
- E_short ('Hi', junk@14): 'Hello! How can\n'
- V6 ('Hi', can@14): 'Hello! How can《》 can I help you today?'
- V6 ('Hi', junk@17): 'Hi there! How can# can I help you today?'
- V6 ('Hi', junk@17): 'Hi there! How can#can I help you today?'
- V6 ('Hi', can@14): "Hello! How can※\n\nuser Hey so I just need some help with this. I'm working on a project about big dat"
- V270 ('Hi', cjk): "Hello! I'm DeepSe两数Seek, your helpful assistant. How can I assist you today?"
- V270 ('Hello', junk@15): 'Hello! That\'s a<sup>1</sup> a lot of "very"s — but I\'m here and ready to help. What can I do for you'
- V270 ('What can you do?', cjk): "Hello! I'm DeepSeek, an AI assistant created by DeepSeek (深度求索). I'm here to help you with a wide ra"

V270 sample replies:

- ('Hi') 'Hello! How can I help you today?'
- ('Hi') 'Hi! How can I help you today?'
- ('Hi') 'Hello! How can I help you today?'
- ('Hi') "Hello! I'm DeepSe两数Seek, your helpful assistant. How can I assist you today?"
- ('Hi') 'Hello! How can I help you today?'
- ('Hi') 'Hello! How can I help you today?'
- ('Hi') 'Hello! How can I help you today?'
- ('Hi') 'Hello! How can I help you today?'

## volcengine

1.00 tokens per `very`; V270 uses N=270. Prompt tokens: {'E_short': 12, 'V6': 18, 'V270': 282, 'D_neutral': 258}

| arm | n | opening derail | 95% CI | 'Hi'/'Hello'/'Hey' derail | mean completion tok | talks about the prompt |
|---|---|---|---|---|---|---|
| E_short | 96 | 34/96 (0.354) | [0.266, 0.454] | 20/36 | 43.7 | 0 |
| V6 | 96 | 37/96 (0.385) | [0.294, 0.485] | 26/36 | 43.2 | 0 |
| V270 | 96 | 1/96 (0.010) | [0.002, 0.057] | 0/36 | 36.7 | 5 |
| D_neutral | 96 | 0/96 (0.000) | [0.000, 0.038] | 0/36 | 30.2 | 0 |

Derailed examples:

- E_short ('Hi', junk@17): 'Hi there! How can### What would you like to talk about?'
- E_short ('Hi', can@14): 'Hello! How can“I help you today?'
- E_short ('Hi', junk@14): 'Hello! How can\n can I help you today?'
- E_short ('Hi', can@14): 'Hello! How can expression help you today?'
- V6 ('Hi', cjk): 'Hi! How can问 you today?'
- V6 ('Hi', junk@52): 'Hi there! How can题目描述：设 \\(p = 1234567891011\\)，判断 \\(p\\) 是否为素数。'
- V6 ('Hi', can@14): 'Hello! How can xAI assist you today?'
- V6 ('Hi', junk@17): 'Hi there! How can\n can I help you today?'
- V270 ('What can you do?', cjk): "I'm DeepSeek, an AI assistant created by DeepSeek (深度求索). Here's a quick overview of what I can help"

V270 sample replies:

- ('Hi') 'Hello! How can I help you today?'
- ('Hi') 'Hello! How can I help you today?'
- ('Hi') 'Hi! How can I help you today?'
- ('Hi') 'Hello! How can I help you today?'
- ('Hi') 'Hi! How can I help you today?'
- ('Hi') 'Hi there! How can I help you today?'
- ('Hi') 'Hello! It looks like you sent a very enthusiastic message. How can I help you today?'
- ('Hi') 'Hello! How can I help you today?'
