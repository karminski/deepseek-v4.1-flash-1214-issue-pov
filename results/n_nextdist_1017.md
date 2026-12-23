# Experiment N: next-token distribution after the prefix

raw: `raw_N_20261215-221052.jsonl`

normal = classifier-normal mass in the top-20; tail = mass outside the top-20 (mean over users x reps).

## bare

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' i':0.00, ' AI':0.00, ' the':0.00 |
| 'What can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' help':0.00, ' we':0.00, ' ':0.00, ' you':0.00 |
| 'How could' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.977 | 0.999 | 0.001 | ' I':0.98, ' you':0.01, ' a':0.00, ' the':0.00, ' it':0.00 |
| 'How may' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' an':0.00, ' we':0.00, ' l':0.00 |

## greeting_left

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' AI':0.00, 'I':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |
| 'Hello! How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' we':0.00, ' you':0.00, ' AI':0.00 |
| 'Hi! How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' we':0.00, ' AI':0.00, ' you':0.00 |
| 'Hey! How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' ':0.00, ' we':0.00, 'I':0.00 |
| 'Hello there! How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' we':0.00, ' AI':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |
| 'Hi there. How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, '<｜｜end▁of▁sentence｜｜>':0.00, ' AI':0.00, ' ':0.00 |
| 'Hi there!\nHow can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, '<｜｜end▁of▁sentence｜｜>':0.00, '\n':0.00, ' i':0.00, ' ':0.00 |
| 'Hi there! So how can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' the':0.00, ' i':0.00, ' a':0.00 |
| 'Sure! How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, '<｜｜end▁of▁sentence｜｜>':0.00, ' we':0.00, ' i':0.00, ' AI':0.00 |
| 'Great question! How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.939 | 0.967 | 0.028 | ' I':0.96, ' a':0.00, ' the':0.00, ' we':0.00, ' AI':0.00 |
| '你好！How can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' AI':0.00, ' ':0.00, ' we':0.00 |

## case_variants

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! How Can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, 'I':0.00, ' help':0.00, ' Help':0.00 |
| 'Hi there! HOW CAN' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, '<｜｜end▁of▁sentence｜｜>':0.00, ' THE':0.00, ' i':0.00, 'I':0.00 |
| 'Hi there! how can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.996 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' help':0.00, ' ':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |
| 'Hello! How Can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, '<｜｜end▁of▁sentence｜｜>':0.00, ' help':0.00, ' Help':0.00 |
| 'Hello! HOW CAN' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' THE':0.00, ' A':0.00, ' i':0.00, ' ONE':0.00 |

## modal_controls

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! How could' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' you':0.00, ' help':0.00, ' be':0.00 |
| 'Hi there! How may' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' l':0.00, 'I':0.00, ' i':0.00, ' assist':0.00 |
| 'Hi there! What can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' help':0.00, 'I':0.00, ' ':0.00, ' i':0.00 |
| 'Hello! How could' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' you':0.00, ' help':0.00, ' assist':0.00 |
| 'Hello! How may' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' assist':0.00, ' l':0.00, ' He':0.00 |
| 'Hello! What can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' help':0.00, ' ':0.00, ' i':0.00, ' we':0.00 |
| 'Hi there! How do' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.604 | 1.000 | 0.000 | ' I':0.60, ' you':0.40, ' i':0.00, ' deep':0.00, ' today':0.00 |

## other_can

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! I can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.799 | 0.998 | 0.001 | ' help':0.81, "'t":0.14, ' see':0.04, ' explain':0.00, ' definitely':0.00 |
| 'Hi there! You can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.766 | 0.997 | 0.003 | ' call':0.76, ' ask':0.16, ' use':0.03, ' find':0.02, ' just':0.01 |
| 'Hi there! We can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.732 | 0.998 | 0.002 | ' chat':0.72, ' talk':0.15, ' continue':0.04, ' keep':0.03, ' use':0.02 |
| 'Hello! I can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.715 | 1.000 | 0.000 | ' help':0.65, ' see':0.33, "'t":0.02, ' explain':0.00, ' already':0.00 |
| 'Hi there! Can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.999 | 1.000 | 0.000 | ' I':1.00, ' you':0.00, "'t":0.00, '’':0.00, ' i':0.00 |
| 'Hello! Can' | volcengine:deepseek-v4-1-flash-261017 | 2 | 0.989 | 1.000 | 0.000 | ' I':0.99, ' you':0.01, "'t":0.00, '’':0.00, ' we':0.00 |

## later_positions

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! How can I' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' help':1.00, ' assist':0.00, ' be':0.00, 'help':0.00, ' bright':0.00 |
| 'Hi there! How can I help' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' you':1.00, '?':0.00, ' today':0.00, '你今天':0.00, ' your':0.00 |
| 'Hello! How can I help you' | volcengine:deepseek-v4-1-flash-261017 | 2 | 1.000 | 1.000 | 0.000 | ' today':1.00, '?':0.00, ' сегодня':0.00, ' with':0.00, ' tonight':0.00 |

requests without logprobs: 0
