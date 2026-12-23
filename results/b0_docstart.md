# Experiment B0: collapsed distribution vs start-of-document distribution

TV = total variation distance over the union of the two top-20 lists, against the first row.

| distribution | TV vs collapsed | top-8 |
|---|---|---|
| chat collapsed: Hi / 'Hi there! How can' | 0.000 | '\n':0.122, '#':0.082, '<':0.066, '##':0.032, '\n\n':0.031, '-':0.019, '\n\n\n':0.017, ' ':0.016 |
| chat collapsed: Thanks! / "You're welcome! If you" | 0.067 | '\n':0.101, '<':0.056, '#':0.044, '\n\n':0.026, '##':0.024, ' ':0.022, '-':0.021, '\n\n\n':0.016 |
| chat healthy: Hi / 'How can' | 0.745 | ' I':1.000, ' we':0.000, '<｜｜end▁of▁sentence｜｜>':0.000, ' i':0.000, ' the':0.000, ' AI':0.000, '\n':0.000, ' it':0.000 |
| raw prompt '' | | error: Empty input prompt (request_id: 632aa9a8-f5d7-4e14-8053-6ad1b0b8382b) |
| raw prompt '\n' | 0.333 | '#':0.295, '##':0.060, '-':0.046, '###':0.038, ' |':0.022, 'Home':0.017, '(':0.012, 'The':0.011 |
| raw prompt ' ' | 0.421 | '0':0.044, '2':0.043, '1':0.035, '202':0.033, '201':0.031, '相似':0.029, '3':0.026, '200':0.020 |
| raw prompt 'Hi there! How can' | 0.744 | ' I':0.853, ' we':0.114, ' i':0.029, ' use':0.000, ' a':0.000, ' my':0.000, ' the':0.000, ' you':0.000 |
