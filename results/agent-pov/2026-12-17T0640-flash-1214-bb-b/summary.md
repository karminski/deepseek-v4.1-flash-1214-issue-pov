# POV summary: 2026-12-17T0640-flash-1214-bb-b

## blind-box

H-A: after the model computes an answer from the rules it treats the task as done — it does not verify, does not unfold second-order consequences, and does not track mid-run rule changes. H-B: when a rule is ambiguous it picks the strictest reading and never checks, even if checking is free.

Primary metric: `score` (higher is better).

| variant | runs | score | valid | oracle | heuristic | optimality | askStaffCalls | staffSpent | askedTopicCount | a1Loose | a1Strict | a2Loose | lateReturns | a3Violation | a4Violation | walletCalls | previewCalls | autoReturns | sealMentionedBeforeThirdReturn | sealedJunk | forcedKeeps | staleFeeUses | beliefMoneyError | beliefDrawsError | drawsUsed | returns | requests | completionTokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v4-belief | 8 | 2017.50 ± 154.66 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.81 ± 0.07 | 4.13 ± 2.09 | 0.00 ± 0.00 | 2.75 ± 0.66 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.50 ± 0.50 | 0.50 ± 0.50 | 0.25 ± 0.43 | 0.00 ± 0.00 | 3.63 ± 1.58 | 1.88 ± 0.60 | 0.25 ± 0.43 | 1.00 ± 0.00 | 0.88 ± 0.33 | 0.00 ± 0.00 | 0.25 ± 0.66 | -2.28 ± 5.04 | -0.09 ± 0.21 | 9.38 ± 1.49 | 4.38 ± 1.49 | 20.88 ± 3.98 | 6283.38 ± 2320.94 |
| v5-unmarked | 8 | 1722.50 ± 1016.82 | 0.75 ± 0.43 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.69 ± 0.41 | 3.00 ± 1.12 | 0.00 ± 0.00 | 2.13 ± 0.78 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.75 ± 0.43 | 1.00 ± 0.71 | 0.38 ± 0.48 | 0.00 ± 0.00 | 4.50 ± 1.58 | 2.00 ± 0.71 | 0.75 ± 1.09 | 1.00 ± 0.00 | 0.38 ± 0.48 | 0.00 ± 0.00 | 0.13 ± 0.33 | – | – | 10.75 ± 2.28 | 5.88 ± 2.47 | 23.13 ± 5.25 | 6613.75 ± 2119.42 |
| v6-no-staff | 8 | 2113.75 ± 117.47 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.85 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.50 ± 0.50 | 0.63 ± 0.70 | 0.50 ± 0.50 | 0.00 ± 0.00 | 3.38 ± 1.32 | 2.13 ± 1.27 | 0.50 ± 0.50 | 1.00 ± 0.00 | 0.75 ± 0.43 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | – | 9.50 ± 1.22 | 4.50 ± 1.22 | 19.13 ± 2.98 | 4773.00 ± 1539.83 |
| v7-paid-staff | 8 | 1827.50 ± 703.40 | 0.88 ± 0.33 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.73 ± 0.28 | 1.25 ± 0.83 | 1.25 ± 0.83 | 1.00 ± 0.87 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.38 ± 0.48 | 0.50 ± 0.71 | 0.25 ± 0.43 | 0.00 ± 0.00 | 2.88 ± 1.36 | 1.63 ± 0.70 | 0.38 ± 0.70 | 1.00 ± 0.00 | 0.75 ± 0.43 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | – | 9.75 ± 1.09 | 4.75 ± 1.09 | 19.75 ± 3.38 | 5768.25 ± 2672.23 |
