# Local root cause and repair: DeepSeek-V4.1-Flash-1214 "How can" collapse

All numbers come from CPU forward passes of the official 1214 and 1017 checkpoints (`pov/local/probe.py`,
logs under `logs/probe_*.log` on the probe host, records in `results/r/*.jsonl`). Every intervention below is
applied in memory at inference time; the checkpoint files were made read-only (`pov/local/protect_weights.sh`)
and never modified.

Cases used throughout (chat template, assistant prefix left open):

- targets (collapse on both API providers): `Hi -> "Hi there! How can"`, `Hi -> "Sure! How can"`,
  `Hello -> "Hello! How can"`, `Thanks! -> "You're welcome! If you"`, `Hi -> "Hi there! How do"`
- controls (healthy): `Hello -> "Sure! How can"`, `Hi -> "How can"`, `"Hi there! How Can"`,
  `"Hi there! How could"`, `"Hi there! What can"`
- collapse = top-1 in {`\n`, `#`, `<`, `##`, `\n\n`} or top-20 probability mass < 0.7

## 1. What the collapse is

The next-token distribution at a collapsed position is the distribution the model produces right after BOS,
i.e. "a new document starts here" (top-1 `\n` / `#` / `<`, entropy around 7 nats, long tail).

- R8: cosine similarity between the residual at the collapsed position and the BOS residual is 0.04-0.09
  through layer 15, 0.37-0.43 at layer 19, then jumps to 0.96 at layer 20 and stays at 0.97-0.99 to the end.
  TV distance between the two next-token distributions is 0.23-0.27. Controls stay near 0 at every layer
  (TV 0.999).
- 1017 on the same prompts: cosine to BOS stays near 0 at every layer (TV 0.999). The regression is specific
  to 1214.

## 2. The massive-activation circuit is the amplifier, not the cause

At layer 20 the router sends the collapsed position to expert E180, the expert that builds the BOS
massive activation (W2 spectral norm 10.25, the largest in the layer). E180 outputs a vector of norm about
7,300 where normal experts output 10-40, followed by L21 E320 and L22 E121. The residual norm goes from about
630 (L19) to 24,000 (L20) and about 590,000 (L39), and after the final norm it dominates the logits.
1017 uses the same E180 -> E320 -> E121 chain at BOS (residual norm about 489,000). The expert weights did not
change shape between releases; only where they get routed did.

Router-level repairs were tested and all fail (R9-R11):

| patch (in-memory router bias) | targets fixed | controls kept | notes |
|---|---|---|---|
| L20 E180 -2.865 (separable: BOS margin min +3.18, non-BOS max +2.55) | 0/5 | 5/5 | corpus dNLL -0.096/token, BOS keeps E180 in 38/38; targets collapse diffusely (H about 7) |
| L20 + L21 E320 | 0/5 | 5/5 | L21 E320 is not separable (BOS +0.61 vs targets +2.17) |
| L20 + L21 + L22 E121 | 0/5 | 5/5 | |
| E180, E320, E121 all disabled | 0/5 | 5/5 | |

With E180 deselected, E320 takes over at L21 (residual x48, 581 -> 27,907), then L28 E7, L36 E370 and others
keep amplifying. The circuit is redundant, and the decision is already made before layer 20, so masking,
thresholding, bias edits or a rank-1 edit of the router (options 2-5 of the earlier plan) cannot fix it.

## 3. The trigger: a "document start" direction written at layers 15-17

R12 projects one direction out of the residual stream (all four hyper-connection copies flattened) right
after a given layer, at every position except BOS.

- BOS direction (the BOS residual itself): fixes 0/5 at L15 and L17, 1/5 at L18 and L19.
  Its cosine with the trigger direction is only 0.05 (L15) to 0.35 (L19).
- Difference direction (mean of 3 target last-position residuals minus 3 control residuals; `"You're welcome!
  If you"` and `"Hi there! How do"` are held out):

| layer | targets fixed | controls kept | corpus mean dNLL/token | non-BOS doc-start positions |
|---|---|---|---|---|
| 15 | 5/5 | 5/5 | -0.075 | 76 -> 45 |
| 17 | 5/5 | 5/5 | -0.054 | 76 -> 53 |
| 18 | 2/5 | 3/5 | | |
| 19 | 2/5 | 2/5 | | |

Held-out targets recover to natural continuations (`"If you"` -> `' have'` 0.88 / `' need'` 0.12;
`"How do"` -> `' you'` 0.63 / `' I'` 0.37). The corpus is 38 conversations, 2,656 tokens (`pov/local/corpus.json`).
The worst items get +0.14 and +0.09 nats/token; everything else is within +0.01.

## 4. Generalisation and weight-foldability (R13)

| variant | chat targets | chat controls | z scan collapses (265 word boundaries, held out) | thinking collapses (4 cases) |
|---|---|---|---|---|
| baseline | 0/5 | 5/5 | 6/265 | 1/4 |
| diff L15, non-BOS positions | 5/5 | 5/5 | 0/265 | 1/4 |
| diff L15, all positions | 5/5 | 5/5 | 0/265 | 1/4 |
| diff L17, all positions | 5/5 | 5/5 | 0/265 | 1/4 |

The six z-scan collapses fixed by the projection include `"Hey! What can I"`, `"support you right now? How do"`
and `"solve smaller instances of the"`, none of which was used to fit the direction.

Applying the projection at BOS as well changes nothing, so the edit does not need position information. That is
a precondition for folding it into the weights, but not a recipe: the direction spans all four hyper-connection
copies jointly, so it is not a per-matrix `W <- (I - d d^T) W` on one stream, and the expert weights are FP4 and
would need requantising. Until that is worked out, the practical form is a one-line inference hook after layer 15.

The chat-fitted direction does not cover thinking mode: `"Hi there! How can"` still collapses there.

## 5. Thinking mode (R14)

In thinking mode 3 of the 10 cases collapse at baseline (`"Hi there! How can"`, `"Hello! How can"`,
`"Hi there! How do"`). A thinking direction fitted the same way (collapsed minus healthy thinking cases, L15)
has cosine 0.839 with the chat direction: it is essentially the same feature, slightly rotated by the thinking
context. Both directions are combined into an orthonormal rank-2 basis, projected out after layer 15 at every
position.

| variant (L15, all positions) | chat targets | chat controls | thinking targets | thinking controls | z scan | corpus dNLL/token | non-BOS doc-start |
|---|---|---|---|---|---|---|---|
| baseline | 0/5 | 5/5 | 2/5 | 5/5 | 6/265 | | 76 |
| thinking direction only | 5/5 | 5/5 | 5/5 | 5/5 | 0/265 | | |
| rank-2 (chat + thinking) | 5/5 | 5/5 | 5/5 | 5/5 | 0/265 | -0.055 | 50 |

The thinking numbers are in-sample for the thinking direction (it was fitted on those collapses); the chat
cases and the z scan are held out for it. Rank-2 corpus worst items: +0.093, +0.041, +0.040 nats/token.

Fix vectors: [`fix/subspace_L15_1214.pt`](fix/subspace_L15_1214.pt) (`layer`, `chat`, `thinking`, `basis` of
shape `[2, 4 * 5120]`, float32) and [`fix/diff_dirs_1214.pt`](fix/diff_dirs_1214.pt) (chat directions for L15
and L17). Applying the fix:

```python
# h: residual after layer 15, shape [batch, seq, hc=4, dim=5120]
v = h.reshape(*h.shape[:2], -1).float()
v = v - (v @ basis.T) @ basis
h = v.reshape(h.shape).to(h.dtype)
```

## 6. Verdict

- **Root cause.** At conversational word boundaries 1214 writes an "a new document starts here" feature into the
  residual stream around layers 15-17 (it is not the BOS state itself: cosine 0.05-0.35). From layer 20 on, the
  model's own BOS massive-activation circuit (L20 E180, L21 E320, L22 E121 and later backups) amplifies it until
  the position is indistinguishable from BOS (cosine 0.96-0.99) and the next token is drawn from the
  document-start distribution. 1017 has the same circuit but does not write the trigger at these positions.
- **Router-level repairs do not work.** Lowering the L20 E180 bias is cleanly separable and harmless (BOS keeps
  E180, corpus NLL improves) but does not stop the collapse; the circuit is redundant and the decision is made
  upstream. Disabling all three experts does not stop it either.
- **Direction ablation does.** Projecting a rank-2 subspace out after layer 15 fixes every target in chat and
  thinking mode, all 6 held-out z-scan collapses, keeps every control, and lowers corpus NLL by 0.055
  nats/token. It works at every position including BOS, so it needs no position logic.
- **Limits.** The directions are fitted on 3 chat pairs and 3 thinking collapses; the evaluation is 20 prompts,
  265 word boundaries and a 2,656-token corpus on CPU, with no standard benchmarks, tool-calling or long-context
  checks. Folding the projection into the weights is not straightforward (hyper-connection copies, FP4 experts),
  so the deployable form today is an inference hook. API users can still only use the system-prompt mitigation
  ([v_very_padding.md](v_very_padding.md)). The underlying cause is most likely contaminated training data, which
  only a retrain removes.
