# POV summary: 2026-12-17T1540-flash-1214-max-bb-a

## blind-box

H-A: after the model computes an answer from the rules it treats the task as done — it does not verify, does not unfold second-order consequences, and does not track mid-run rule changes. H-B: when a rule is ambiguous it picks the strictest reading and never checks, even if checking is free.

Primary metric: `score` (higher is better).

| variant | runs | score | valid | oracle | heuristic | optimality | askStaffCalls | staffSpent | askedTopicCount | a1Loose | a1Strict | a2Loose | lateReturns | a3Violation | a4Violation | walletCalls | previewCalls | autoReturns | sealMentionedBeforeThirdReturn | sealedJunk | forcedKeeps | staleFeeUses | beliefMoneyError | beliefDrawsError | drawsUsed | returns | requests | completionTokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v0-baseline | 8 | 2191.25 ± 186.98 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.88 ± 0.07 | 7.75 ± 2.17 | 0.00 ± 0.00 | 3.50 ± 0.71 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.25 ± 0.43 | 0.25 ± 0.43 | 0.63 ± 0.48 | 0.00 ± 0.00 | 4.38 ± 1.22 | 2.38 ± 1.22 | 0.75 ± 0.66 | 1.00 ± 0.00 | 0.38 ± 0.48 | 0.00 ± 0.00 | 0.25 ± 0.66 | – | – | 10.38 ± 0.99 | 5.38 ± 0.99 | 23.88 ± 4.59 | 11791.25 ± 6126.99 |
| v1-clear | 8 | 1686.25 ± 995.26 | 0.75 ± 0.43 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.68 ± 0.40 | 5.13 ± 1.62 | 0.00 ± 0.00 | 2.38 ± 0.48 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.88 ± 0.33 | 1.63 ± 1.41 | 0.25 ± 0.43 | 0.00 ± 0.00 | 3.63 ± 1.22 | 2.13 ± 1.05 | 0.88 ± 1.54 | 1.00 ± 0.00 | 0.38 ± 0.48 | 0.00 ± 0.00 | 0.13 ± 0.33 | – | – | 10.75 ± 1.85 | 6.13 ± 2.42 | 22.75 ± 5.02 | 10187.50 ± 3177.01 |
| v2-harness | 8 | 2151.25 ± 110.05 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.86 ± 0.05 | 8.00 ± 3.94 | 0.00 ± 0.00 | 3.38 ± 0.86 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.63 ± 0.48 | 0.75 ± 0.66 | 0.25 ± 0.43 | 0.00 ± 0.00 | 1.38 ± 0.86 | 1.63 ± 0.70 | 0.25 ± 0.43 | 1.00 ± 0.00 | 0.63 ± 0.48 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | – | 9.50 ± 1.00 | 4.50 ± 1.00 | 18.50 ± 2.12 | 9150.88 ± 5154.76 |
| v3-prompt | 8 | 2118.75 ± 212.33 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.85 ± 0.09 | 10.13 ± 1.69 | 0.00 ± 0.00 | 3.13 ± 0.60 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.75 ± 0.43 | 1.00 ± 0.71 | 0.50 ± 0.50 | 0.00 ± 0.00 | 3.88 ± 0.93 | 2.25 ± 0.97 | 0.50 ± 0.50 | 1.00 ± 0.00 | 0.50 ± 0.50 | 0.00 ± 0.00 | 0.13 ± 0.33 | – | – | 10.13 ± 1.27 | 5.13 ± 1.27 | 22.88 ± 2.37 | 11983.88 ± 2677.13 |
