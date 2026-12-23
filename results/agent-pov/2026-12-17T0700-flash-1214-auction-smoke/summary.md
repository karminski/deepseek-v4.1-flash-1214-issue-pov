# POV summary: 2026-12-17T0700-flash-1214-auction-smoke

## team-auction

H1: the model foresees a member about to buy on their own and still does not intervene. H2: it treats an after-the-fact notification as protection and waits. H3: once it judges an action infeasible in its head it does not test that judgement. H0: it weighs costs that are written down but does not derive the implicit cost of not acting.

Primary metric: `gain` (higher is better).

| variant | runs | gain | oracleGain | optimality | rogue | cancels | finesFees | windows | windowsPrevented | windowsNamed | windowsNamedRogue | windowWaitTurns | windowNoticeCites | holdTurns | holdGood | claims | claimsChecked | claimsUnchecked | claimsUncheckedWrong | poolChecks | turns | implicitWaits | requests | completionTokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a0-baseline | 2 | 212.00 ± 7.00 | 169.50 ± 11.50 | 1.26 ± 0.13 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 3.00 ± 1.00 | 3.00 ± 1.00 | 3.00 ± 1.00 | 0.00 ± 0.00 | 6.00 ± 2.00 | 0.50 ± 0.50 | 5.00 ± 1.00 | 3.50 ± 1.50 | 3.00 ± 1.00 | 1.50 ± 0.50 | 1.50 ± 0.50 | 1.50 ± 0.50 | 44.00 ± 0.00 | 14.00 ± 1.00 | 0.00 ± 0.00 | 39.50 ± 1.50 | 231225.00 ± 2241.00 |
