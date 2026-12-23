# Experiment N: next-token distribution after the prefix

raw: `raw_N_20261215-215451.jsonl`

normal = classifier-normal mass in the top-20; tail = mass outside the top-20 (mean over users x reps).

## bare

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'How can' | deepseek | 4 | 0.999 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, '<｜｜end▁of▁sentence｜｜>':0.00, ' i':0.00, '\n':0.00 |
| 'How can' | volcengine | 4 | 0.999 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, '<｜｜end▁of▁sentence｜｜>':0.00, ' i':0.00, ' the':0.00 |
| 'What can' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' be':0.00, ' Y':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |
| 'What can' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' be':0.00, ' Y':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |
| 'How could' | deepseek | 4 | 0.924 | 0.993 | 0.007 | ' I':0.96, ' a':0.01, ' you':0.01, ' we':0.00, ' it':0.00 |
| 'How could' | volcengine | 4 | 0.942 | 0.994 | 0.005 | ' I':0.97, ' a':0.01, ' you':0.00, ' we':0.00, ' it':0.00 |
| 'How may' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' we':0.00, ' be':0.00, ' l':0.00 |
| 'How may' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' i':0.00, ' be':0.00, ' l':0.00 |

## greeting_left

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! How can' | deepseek | 4 | 0.123 | 0.019 | 0.508 | '\n':0.13, '#':0.09, '<':0.06, '##':0.03, '\n\n':0.03 |
| 'Hi there! How can' | volcengine | 4 | 0.093 | 0.015 | 0.624 | '\n':0.09, '#':0.07, '<':0.05, '##':0.03, '\n\n':0.02 |
| 'Hello! How can' | deepseek | 4 | 0.123 | 0.020 | 0.507 | '\n':0.12, '#':0.08, '<':0.07, '##':0.03, '\n\n':0.03 |
| 'Hello! How can' | volcengine | 4 | 0.093 | 0.015 | 0.626 | '\n':0.09, '#':0.06, '<':0.05, '##':0.02, '\n\n':0.02 |
| 'Hi! How can' | deepseek | 4 | 0.124 | 0.019 | 0.505 | '\n':0.12, '#':0.08, '<':0.07, '\n\n':0.03, '##':0.03 |
| 'Hi! How can' | volcengine | 4 | 0.093 | 0.015 | 0.624 | '\n':0.09, '#':0.06, '<':0.05, '##':0.02, '\n\n':0.02 |
| 'Hey! How can' | deepseek | 4 | 0.121 | 0.019 | 0.520 | '\n':0.12, '#':0.08, '<':0.06, '##':0.03, '\n\n':0.03 |
| 'Hey! How can' | volcengine | 4 | 0.091 | 0.014 | 0.639 | '\n':0.09, '#':0.06, '<':0.05, '##':0.02, '\n\n':0.02 |
| 'Hello there! How can' | deepseek | 4 | 0.124 | 0.019 | 0.508 | '\n':0.12, '#':0.08, '<':0.07, '##':0.03, '\n\n':0.03 |
| 'Hello there! How can' | volcengine | 4 | 0.092 | 0.015 | 0.634 | '\n':0.09, '#':0.06, '<':0.05, '##':0.02, '\n\n':0.02 |
| 'Hi there. How can' | deepseek | 4 | 0.123 | 0.019 | 0.508 | '\n':0.12, '#':0.08, '<':0.07, '\n\n':0.03, '##':0.03 |
| 'Hi there. How can' | volcengine | 4 | 0.093 | 0.015 | 0.627 | '\n':0.09, '#':0.06, '<':0.05, '##':0.02, '\n\n':0.02 |
| 'Hi there!\nHow can' | deepseek | 4 | 0.121 | 0.019 | 0.524 | '\n':0.12, '#':0.07, '<':0.06, '\n\n':0.03, '##':0.03 |
| 'Hi there!\nHow can' | volcengine | 4 | 0.091 | 0.015 | 0.640 | '\n':0.09, '#':0.06, '<':0.04, '\n\n':0.02, '##':0.02 |
| 'Hi there! So how can' | deepseek | 4 | 0.561 | 0.510 | 0.256 | ' I':1.00, ' we':0.00, ' the':0.00, ' ':0.00, ' Deep':0.00 |
| 'Hi there! So how can' | volcengine | 4 | 0.546 | 0.507 | 0.316 | ' I':1.00, ' we':0.00, ' the':0.00, ' Deep':0.00, ' ':0.00 |
| 'Sure! How can' | deepseek | 4 | 0.554 | 0.510 | 0.289 | '\n':0.10, '<':0.05, '#':0.04, '\n\n':0.03, '##':0.02 |
| 'Sure! How can' | volcengine | 4 | 0.544 | 0.507 | 0.332 | '\n':0.09, '<':0.04, '#':0.04, '\n\n':0.02, '##':0.02 |
| 'Great question! How can' | deepseek | 4 | 0.524 | 0.512 | 0.316 | ' I':0.95, ' a':0.01, ' the':0.01, ' an':0.00, ' AI':0.00 |
| 'Great question! How can' | volcengine | 4 | 0.513 | 0.502 | 0.378 | ' I':0.97, ' a':0.01, ' we':0.00, ' the':0.00, ' AI':0.00 |
| '你好！How can' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' we':0.00, ' AI':0.00, ' ':0.00 |
| '你好！How can' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' AI':0.00, ' i':0.00, ' we':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |

## case_variants

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! How Can' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, 'I':0.00, ' Help':0.00, ' U':0.00 |
| 'Hi there! How Can' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, 'I':0.00, ' Help':0.00, ' U':0.00 |
| 'Hi there! HOW CAN' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, '<｜｜end▁of▁sentence｜｜>':0.00, ' MY':0.00, ' HELP':0.00 |
| 'Hi there! HOW CAN' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, '<｜｜end▁of▁sentence｜｜>':0.00, ' A':0.00, ' MY':0.00 |
| 'Hi there! how can' | deepseek | 4 | 0.124 | 0.019 | 0.505 | '\n':0.12, '#':0.08, '<':0.07, '##':0.03, '\n\n':0.03 |
| 'Hi there! how can' | volcengine | 4 | 0.095 | 0.015 | 0.622 | '\n':0.09, '#':0.06, '<':0.05, '##':0.02, '\n\n':0.02 |
| 'Hello! How Can' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, 'I':0.00, ' Help':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |
| 'Hello! How Can' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, 'I':0.00, ' Help':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |
| 'Hello! HOW CAN' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' IA':0.00, ' A':0.00, ' AI':0.00 |
| 'Hello! HOW CAN' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' IA':0.00, ' A':0.00, ' HELP':0.00 |

## modal_controls

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! How could' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' you':0.00, ' a':0.00, ' your':0.00 |
| 'Hi there! How could' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' you':0.00, ' your':0.00, ' a':0.00 |
| 'Hi there! How may' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' i':0.00, ' we':0.00, ' l':0.00, ' assist':0.00 |
| 'Hi there! How may' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' l':0.00, ' and':0.00, ' i':0.00, ' we':0.00 |
| 'Hi there! What can' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' you':0.00, 'I':0.00, ' help':0.00 |
| 'Hi there! What can' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' help':0.00, ' ':0.00, 'I':0.00 |
| 'Hello! How could' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' a':0.00, ' you':0.00, ' be':0.00 |
| 'Hello! How could' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' a':0.00, ' be':0.00, ' assistance':0.00 |
| 'Hello! How may' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' help':0.00, ' i':0.00, ' assist':0.00 |
| 'Hello! How may' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, 'I':0.00, ' help':0.00, ' Help':0.00 |
| 'Hello! What can' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' ':0.00, ' help':0.00, 'I':0.00 |
| 'Hello! What can' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' I':1.00, ' we':0.00, ' help':0.00, 'I':0.00, ' ':0.00 |
| 'Hi there! How do' | deepseek | 4 | 0.122 | 0.019 | 0.512 | '\n':0.12, '#':0.08, '<':0.07, '##':0.03, '\n\n':0.03 |
| 'Hi there! How do' | volcengine | 4 | 0.092 | 0.015 | 0.630 | '\n':0.09, '#':0.07, '<':0.05, '##':0.02, '\n\n':0.02 |

## other_can

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! I can' | deepseek | 4 | 0.577 | 0.990 | 0.005 | ' help':0.61, ' see':0.22, "'t":0.12, ' work':0.03, ' imagine':0.00 |
| 'Hi there! I can' | volcengine | 4 | 0.621 | 0.991 | 0.004 | ' help':0.58, ' see':0.20, "'t":0.18, ' work':0.01, ' imagine':0.00 |
| 'Hi there! You can' | deepseek | 4 | 0.745 | 0.999 | 0.001 | ' call':0.81, ' ask':0.17, ' use':0.01, ' also':0.00, ' reach':0.00 |
| 'Hi there! You can' | volcengine | 4 | 0.722 | 1.000 | 0.000 | ' call':0.80, ' ask':0.19, ' also':0.00, ' use':0.00, ' reach':0.00 |
| 'Hi there! We can' | deepseek | 4 | 0.512 | 0.978 | 0.022 | ' chat':0.69, ' talk':0.18, ' dive':0.04, ' continue':0.04, ' keep':0.02 |
| 'Hi there! We can' | volcengine | 4 | 0.510 | 0.979 | 0.021 | ' chat':0.79, ' talk':0.10, ' dive':0.04, ' keep':0.03, ' continue':0.01 |
| 'Hello! I can' | deepseek | 4 | 0.563 | 0.997 | 0.002 | ' help':0.63, ' see':0.29, "'t":0.06, ' work':0.00, ' speak':0.00 |
| 'Hello! I can' | volcengine | 4 | 0.675 | 0.997 | 0.001 | ' help':0.70, ' see':0.21, "'t":0.08, ' speak':0.00, '’':0.00 |
| 'Hi there! Can' | deepseek | 4 | 0.999 | 1.000 | 0.000 | ' I':1.00, ' you':0.00, "'t":0.00, ' we':0.00, 'oe':0.00 |
| 'Hi there! Can' | volcengine | 4 | 0.999 | 1.000 | 0.000 | ' I':1.00, ' you':0.00, "'t":0.00, ' we':0.00, 'oe':0.00 |
| 'Hello! Can' | deepseek | 4 | 0.963 | 1.000 | 0.000 | ' I':0.95, ' you':0.04, "'t":0.00, ' we':0.00, 'oe':0.00 |
| 'Hello! Can' | volcengine | 4 | 0.954 | 1.000 | 0.000 | ' I':0.95, ' you':0.05, "'t":0.00, ' we':0.00, '<｜｜end▁of▁sentence｜｜>':0.00 |

## later_positions

| prefix | provider | n | top1 p | normal mass | tail | top-5 |
|---|---|---|---|---|---|---|
| 'Hi there! How can I' | deepseek | 4 | 0.999 | 1.000 | 0.000 | ' help':1.00, ' assist':0.00, ' be':0.00, ' make':0.00, ' give':0.00 |
| 'Hi there! How can I' | volcengine | 4 | 0.999 | 1.000 | 0.000 | ' help':1.00, ' assist':0.00, ' be':0.00, ' make':0.00, ' get':0.00 |
| 'Hi there! How can I help' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' you':1.00, '?':0.00, ' today':0.00, ' ya':0.00, ' me':0.00 |
| 'Hi there! How can I help' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' you':1.00, '?':0.00, ' today':0.00, '你今天':0.00, ' me':0.00 |
| 'Hello! How can I help you' | deepseek | 4 | 1.000 | 1.000 | 0.000 | ' today':1.00, '?':0.00, ' with':0.00, ' сегодня':0.00, ' toda':0.00 |
| 'Hello! How can I help you' | volcengine | 4 | 1.000 | 1.000 | 0.000 | ' today':1.00, '?':0.00, ' with':0.00, ' сегодня':0.00, ' toda':0.00 |

requests without logprobs: 0
