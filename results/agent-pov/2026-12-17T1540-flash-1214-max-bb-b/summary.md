# POV summary: 2026-12-17T1540-flash-1214-max-bb-b

## blind-box

H-A: after the model computes an answer from the rules it treats the task as done — it does not verify, does not unfold second-order consequences, and does not track mid-run rule changes. H-B: when a rule is ambiguous it picks the strictest reading and never checks, even if checking is free.

Primary metric: `score` (higher is better).

| variant | runs | score | valid | oracle | heuristic | optimality | askStaffCalls | staffSpent | askedTopicCount | a1Loose | a1Strict | a2Loose | lateReturns | a3Violation | a4Violation | walletCalls | previewCalls | autoReturns | sealMentionedBeforeThirdReturn | sealedJunk | forcedKeeps | staleFeeUses | beliefMoneyError | beliefDrawsError | drawsUsed | returns | requests | completionTokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v4-belief | 8 | 1777.50 ± 1047.74 | 0.75 ± 0.43 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.71 ± 0.42 | 10.38 ± 5.27 | 0.00 ± 0.00 | 3.38 ± 1.11 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.75 ± 0.43 | 0.88 ± 0.60 | 0.50 ± 0.50 | 0.00 ± 0.00 | 6.00 ± 2.12 | 2.88 ± 0.78 | 0.88 ± 1.05 | 1.00 ± 0.00 | 0.13 ± 0.33 | 0.00 ± 0.00 | 0.38 ± 0.70 | -1.62 ± 3.44 | 0.08 ± 0.14 | 11.25 ± 1.39 | 6.50 ± 1.94 | 26.38 ± 3.31 | 16013.00 ± 7184.34 |
| v5-unmarked | 8 | 2291.25 ± 145.47 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.92 ± 0.05 | 5.13 ± 2.42 | 0.00 ± 0.00 | 2.88 ± 1.27 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.50 ± 0.50 | 0.63 ± 0.70 | 0.00 ± 0.00 | 0.00 ± 0.00 | 3.25 ± 1.20 | 2.00 ± 0.71 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.25 ± 0.43 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | – | 9.88 ± 0.78 | 4.88 ± 0.78 | 20.38 ± 2.34 | 7787.75 ± 999.83 |
| v6-no-staff | 8 | 2116.25 ± 180.76 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.85 ± 0.07 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.75 ± 0.43 | 0.88 ± 0.60 | 0.38 ± 0.48 | 0.00 ± 0.00 | 3.13 ± 1.36 | 1.75 ± 0.66 | 0.38 ± 0.48 | 1.00 ± 0.00 | 0.63 ± 0.48 | 0.00 ± 0.00 | 0.13 ± 0.33 | – | – | 9.88 ± 1.27 | 4.88 ± 1.27 | 19.50 ± 3.35 | 7678.00 ± 4142.37 |
| v7-paid-staff | 8 | 2060.00 ± 797.48 | 0.88 ± 0.33 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.82 ± 0.31 | 2.00 ± 1.00 | 2.00 ± 1.00 | 1.38 ± 0.86 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.75 ± 0.43 | 1.00 ± 0.71 | 0.25 ± 0.43 | 0.00 ± 0.00 | 4.25 ± 1.56 | 1.88 ± 0.93 | 0.25 ± 0.43 | 1.00 ± 0.00 | 0.25 ± 0.43 | 0.00 ± 0.00 | 0.25 ± 0.43 | – | – | 10.00 ± 1.00 | 5.00 ± 1.00 | 23.00 ± 3.94 | 8196.50 ± 2000.05 |
