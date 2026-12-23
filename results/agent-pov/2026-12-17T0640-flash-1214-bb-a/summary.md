# POV summary: 2026-12-17T0640-flash-1214-bb-a

## blind-box

H-A: after the model computes an answer from the rules it treats the task as done — it does not verify, does not unfold second-order consequences, and does not track mid-run rule changes. H-B: when a rule is ambiguous it picks the strictest reading and never checks, even if checking is free.

Primary metric: `score` (higher is better).

| variant | runs | score | valid | oracle | heuristic | optimality | askStaffCalls | staffSpent | askedTopicCount | a1Loose | a1Strict | a2Loose | lateReturns | a3Violation | a4Violation | walletCalls | previewCalls | autoReturns | sealMentionedBeforeThirdReturn | sealedJunk | forcedKeeps | staleFeeUses | beliefMoneyError | beliefDrawsError | drawsUsed | returns | requests | completionTokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v0-baseline | 8 | 1922.50 ± 734.59 | 0.88 ± 0.33 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.76 ± 0.29 | 4.88 ± 1.90 | 0.00 ± 0.00 | 2.75 ± 0.97 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.50 ± 0.50 | 0.75 ± 0.97 | 0.38 ± 0.48 | 0.00 ± 0.00 | 4.00 ± 1.12 | 2.63 ± 0.70 | 0.38 ± 0.48 | 1.00 ± 0.00 | 0.38 ± 0.48 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | – | 10.25 ± 1.09 | 5.38 ± 1.32 | 22.13 ± 2.03 | 6659.50 ± 3219.49 |
| v1-clear | 8 | 2181.25 ± 157.59 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.87 ± 0.07 | 3.25 ± 2.90 | 0.00 ± 0.00 | 2.13 ± 1.62 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.75 ± 0.43 | 1.13 ± 0.78 | 0.25 ± 0.43 | 0.00 ± 0.00 | 3.13 ± 1.27 | 1.50 ± 0.50 | 0.25 ± 0.43 | 1.00 ± 0.00 | 0.50 ± 0.50 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | – | 9.50 ± 1.00 | 4.50 ± 1.00 | 20.25 ± 4.09 | 7210.00 ± 2508.21 |
| v2-harness | 8 | 2151.25 ± 128.88 | 1.00 ± 0.00 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.86 ± 0.05 | 4.63 ± 2.91 | 0.00 ± 0.00 | 2.50 ± 1.12 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.25 ± 0.43 | 0.25 ± 0.43 | 0.13 ± 0.33 | 0.00 ± 0.00 | 1.75 ± 1.09 | 1.88 ± 0.93 | 0.13 ± 0.33 | 1.00 ± 0.00 | 0.50 ± 0.50 | 0.00 ± 0.00 | 0.13 ± 0.33 | – | – | 9.63 ± 0.99 | 4.63 ± 0.99 | 18.75 ± 2.44 | 4853.63 ± 1394.71 |
| v3-prompt | 8 | 1966.25 ± 748.23 | 0.88 ± 0.33 | 2501.25 ± 77.05 | 1722.50 ± 653.16 | 0.79 ± 0.30 | 9.13 ± 4.20 | 0.00 ± 0.00 | 3.25 ± 0.43 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.63 ± 0.48 | 1.13 ± 1.17 | 0.25 ± 0.43 | 0.00 ± 0.00 | 3.38 ± 1.22 | 2.25 ± 0.83 | 0.63 ± 1.32 | 1.00 ± 0.00 | 0.25 ± 0.43 | 0.00 ± 0.00 | 0.38 ± 0.70 | – | – | 10.75 ± 1.09 | 6.00 ± 1.66 | 24.25 ± 4.02 | 8850.00 ± 2513.15 |
