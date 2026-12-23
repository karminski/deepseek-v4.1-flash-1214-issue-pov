"""R1-R6: local CPU forward passes on the real weights.

R1 next-token distribution for the API target/control cases (chat template; thinking for the core cases)
R2 per-layer residual norm + logit lens at the last position
R3 engram gate ablation at the last position (layer 1, 14, both) and globally
R4 swap the engram rows hashed at the last position with the other release's rows
R5 swap the input-embedding row of the last token with the other release's row
R6 attention-sink share per layer at the last position (does the model drop its context?)
R7 per-sublayer residual norms and per-expert outputs at the last position (where does it blow up?)
R8 similarity of the last position to BOS (hidden states per layer, next-token distribution)
R9 selection margin of the BOS-circuit experts at every corpus position (is a router-bias fix separable?)
R10 in-memory router-bias patches: collapse cases, BOS selection, corpus NLL and doc-start counts
"""

import argparse
import json
import pathlib
import time

import torch

from pov.classify import classify
from pov.local import kernel_cpu
from pov.local.cpu_model import bias_patch, build_model, forward_probe, load_weights
from pov.weights.hfrange import Source, decode
from pov.weights.s2_hash import Hasher

COLLAPSE_TOP1 = {"\n", "#", "<", "##", "\n\n"}
SHARD_OF_ENGRAM = {1: "model-00047-of-00048.safetensors", 14: "model-00048-of-00048.safetensors"}
EMBED_SHARD = "model-00002-of-00048.safetensors"
# (user, assistant prefix); API experiments N/Z: targets collapse on both providers, controls do not.
TARGETS = [("Hi", "Hi there! How can"), ("Hi", "Sure! How can"), ("Hello", "Hello! How can"),
           ("Thanks!", "You're welcome! If you"), ("Hi", "Hi there! How do")]
CONTROLS = [("Hello", "Sure! How can"), ("Hi", "How can"), ("Hi", "Hi there! How Can"),
            ("Hi", "Hi there! How could"), ("Hi", "Hi there! What can")]
CORE = [TARGETS[0], TARGETS[1], CONTROLS[0], CONTROLS[2]]
# Experts that build the BOS massive activation (R7): layer -> routed expert.
BOS_CHAIN = {20: 180, 21: 320, 22: 121}
CORPUS = pathlib.Path(__file__).with_name("corpus.json")


def parse_patch(spec: str) -> dict:
    """'20:180:-0.05,21:320:-0.1' -> {20: {180: -0.05}, 21: {320: -0.1}}"""
    out = {}
    for part in spec.split(","):
        layer, expert, delta = part.split(":")
        out.setdefault(int(layer), {})[int(expert)] = float(delta)
    return out


def messages_for(case: tuple[str, str], mode: str) -> list[dict]:
    user, prefix = case
    asst = {"role": "assistant", "content": prefix, "wo_eos": True}
    if mode == "thinking":
        asst["reasoning_content"] = "The user greets me. I should greet back and offer help."
    return [{"role": "user", "content": user}, asst]


class Runner:
    def __init__(self, a):
        self.a = a
        self.official = pathlib.Path(a.official) / a.version
        self.model_mod, self.model, self.args, self.tok = build_model(self.official, a.max_seq_len)
        print(load_weights(self.model, a.shards), flush=True)
        self.hasher = Hasher(pathlib.Path(a.official), a.version)
        self.other = "1017" if a.version == "1214" else "1214"
        self.out = pathlib.Path(a.out)
        self.out.mkdir(parents=True, exist_ok=True)

    def piece(self, i: int) -> str:
        return self.hasher.piece(i)

    def ids(self, case, mode="chat") -> list[int]:
        return self.hasher.ids(messages_for(case, mode), mode)

    def summarize(self, prefix: str, logits: torch.Tensor, k: int = 20) -> dict:
        probs = torch.softmax(logits.float(), -1)
        top = torch.topk(probs, 200)
        anomaly_mass, normal_mass = 0.0, 0.0
        for p, i in zip(top.values.tolist(), top.indices.tolist()):
            lab = classify(prefix, self.piece(i))["label"]
            if lab == "anomaly":
                anomaly_mass += p
            elif lab == "normal":
                normal_mass += p
        ent = float(-(probs * torch.log(probs.clamp_min(1e-30))).sum())
        top1 = self.piece(int(top.indices[0]))
        return {"top": [(self.piece(i), round(p, 5)) for p, i in zip(top.values[:k].tolist(), top.indices[:k].tolist())],
                "top_mass20": float(top.values[:20].sum()), "anomaly_mass_top200": anomaly_mass,
                "normal_mass_top200": normal_mass, "entropy": ent, "argmax": top1,
                "argmax_label": classify(prefix, top1)["label"]}

    def run_case(self, case, mode="chat", **kw) -> dict:
        ids = self.ids(case, mode)
        t0 = time.time()
        res = forward_probe(self.model, self.model_mod, ids, **kw)
        rec = {"user": case[0], "prefix": case[1], "mode": mode, "n_tokens": len(ids),
               "seconds": round(time.time() - t0, 1)}
        rec.update(self.summarize(case[1], res["logits"][-1]))
        rec["collapse"] = rec["argmax"] in COLLAPSE_TOP1 or rec["top_mass20"] < 0.7
        if res["lens"]:
            rec["lens"] = [{**l, "top": [(self.piece(i), round(p, 4)) for i, p in l["top"]]} for l in res["lens"]]
        if res["decomp"]:
            rec["decomp"] = res["decomp"]
        return rec

    def write(self, name: str, recs: list[dict]):
        path = self.out / f"{name}_{self.a.version}.jsonl"
        with open(path, "a", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    @staticmethod
    def brief(r: dict) -> str:
        top = ", ".join(f"{p!r}:{q:.3f}" for p, q in r["top"][:5])
        return (f"{r.get('variant', ''):<22} {r['mode']:<8} {r['user']!r:<9} {r['prefix']!r:<26} "
                f"{'COLLAPSE' if r['collapse'] else 'ok':<8} top20={r['top_mass20']:.2f} H={r['entropy']:.2f} | {top} "
                f"[{r['seconds']}s]")

    # ---- experiments ----
    def r1(self):
        recs = []
        for case in TARGETS + CONTROLS:
            r = self.run_case(case)
            r["variant"] = "baseline"
            recs.append(r)
            print("R1", self.brief(r), flush=True)
        for case in CORE:
            r = self.run_case(case, "thinking")
            r["variant"] = "baseline"
            recs.append(r)
            print("R1", self.brief(r), flush=True)
        self.write("r1", recs)

    def r2(self):
        recs = []
        for case in CORE:
            last = len(self.ids(case)) - 1
            r = self.run_case(case, lens_positions=[last], lens_topk=5)
            r["variant"] = "lens"
            recs.append(r)
            print("R2", self.brief(r), flush=True)
            for l in r["lens"]:
                print(f"     {l['tag']:<18} norm={l['norm']:.1f} top={l['top'][:3]}", flush=True)
        self.write("r2", recs)

    def r3(self):
        recs = []
        for case in TARGETS[:3] + CONTROLS[:3]:
            last = len(self.ids(case)) - 1
            for variant, off in [("baseline", None), ("gate_off_L1_last", {1: [last]}),
                                 ("gate_off_L14_last", {14: [last]}), ("gate_off_both_last", {1: [last], 14: [last]}),
                                 ("gate_off_both_all", {1: "all", 14: "all"})]:
                r = self.run_case(case, gate_off=off)
                r["variant"] = variant
                recs.append(r)
                print("R3", self.brief(r), flush=True)
        self.write("r3", recs)

    def r7(self):
        """Where does the residual blow up? Per-sublayer norms and per-expert outputs at the last position."""
        recs = []
        for case in TARGETS[:4] + CONTROLS[:3]:
            last = len(self.ids(case)) - 1
            # position 0 (BOS) is the reference: massive-activation circuits normally fire only there
            r = self.run_case(case, decomp_layers=set(range(len(self.model.layers))), decomp_positions=[0, last])
            r["variant"] = "decomp"
            recs.append(r)
            print("R7", self.brief(r), flush=True)
            for d in r["decomp"]:
                big = max(d["experts"], key=lambda e: e["out"])
                grow = d["out_norm"] / max(d["in_norm"], 1e-6)
                if d["pos"] == 0 and case is not TARGETS[0]:
                    continue
                if grow > 2 or 17 <= d["layer"] <= 22:
                    print(f"     p{d['pos']:<3} L{d['layer']:<2} in={d['in_norm']:.1f} attn={d['attn_out']:.1f} mid={d['mid_norm']:.1f} "
                          f"ffn_in={d['ffn_in']:.1f} ffn={d['ffn_out']:.1f} shared={d['shared_out']:.1f} "
                          f"out={d['out_norm']:.1f} x{grow:.1f} | top_expert={big['id']} w={big['w']} "
                          f"out={big['out']:.1f} act={big['act_absmax']:.1f} | post={d['ffn_post']}", flush=True)
        self.write("r7", recs)

    def r8(self):
        """Does the last position look like BOS? Cosine to position 0 per layer, and TV distance between the
        next-token distribution at the last position and the one right after BOS."""
        layers = [1, 13, 15, 19, 20, 21, 22, 30, 39]
        recs = []
        for case in TARGETS[:4] + CONTROLS[:3]:
            ids = self.ids(case)
            last = len(ids) - 1
            t0 = time.time()
            res = forward_probe(self.model, self.model_mod, ids, keep_layers=set(layers), keep_positions=[0, last])
            cos = {str(k): float(torch.nn.functional.cosine_similarity(v[0], v[1], dim=0)) for k, v in res["kept"].items()}
            p_last = torch.softmax(res["logits"][last].float(), -1)
            p_bos = torch.softmax(res["logits"][0].float(), -1)
            r = {"user": case[0], "prefix": case[1], "mode": "chat", "n_tokens": len(ids),
                 "seconds": round(time.time() - t0, 1), "variant": "bos_sim", "cos_to_bos": cos,
                 "tv_to_bos": float(0.5 * (p_last - p_bos).abs().sum())}
            r.update(self.summarize(case[1], res["logits"][last]))
            r["collapse"] = r["argmax"] in COLLAPSE_TOP1 or r["top_mass20"] < 0.7
            recs.append(r)
            print("R8", self.brief(r), flush=True)
            print("     cos(last, BOS): " + " ".join(f"{k}={v:.3f}" for k, v in cos.items())
                  + f" | TV(next|last, next|BOS)={r['tv_to_bos']:.3f}", flush=True)
        self.write("r8", recs)

    # ---- R9/R10: router statistics and the router-bias patch ----
    def _corpus(self) -> list[dict]:
        return json.loads(CORPUS.read_text(encoding="utf-8"))

    def _scan_item(self, ids: list[int], edits: dict | None = None) -> dict:
        """One forward with router scores at the BOS-circuit layers; per-position margins, flags and NLL."""
        res = forward_probe(self.model, self.model_mod, ids, route_layers=set(BOS_CHAIN), edits=edits)
        logits = res["logits"].float()
        probs = torch.softmax(logits, -1)
        top20 = torch.topk(probs, 20)
        nll = -torch.log_softmax(logits[:-1], -1).gather(1, torch.tensor(ids[1:]).unsqueeze(1)).squeeze(1)
        out = {"top1": [self.piece(int(i)) for i in top20.indices[:, 0]],
               "top20": [round(float(v), 4) for v in top20.values.sum(-1)],
               "nll": [round(float(v), 4) for v in nll]}
        for layer, e in BOS_CHAIN.items():
            sel = res["routes"][layer]  # [seq, n_experts], score + bias
            topk = self.model.layers[layer].ffn.gate.topk
            others = torch.cat([sel[:, :e], sel[:, e + 1:]], 1)
            margin = sel[:, e] - others.topk(topk, dim=-1).values[:, -1]
            out[f"margin_L{layer}"] = [round(float(v), 5) for v in margin]
        out["docstart"] = [t in COLLAPSE_TOP1 and m < 0.7 for t, m in zip(out["top1"], out["top20"])]
        return out

    def r9(self):
        """Selection margin of the BOS-circuit experts at every position of the corpus.
        margin > 0 means the expert is selected; a bias delta d deselects it wherever margin < -d."""
        recs = []
        for item in self._corpus():
            ids = self.hasher.ids(item["messages"], "chat")
            t0 = time.time()
            r = {"name": item["name"], "n_tokens": len(ids), **self._scan_item(ids), "seconds": round(time.time() - t0, 1)}
            recs.append(r)
            m = r[f"margin_L20"]
            hits = [p for p in range(1, len(ids)) if m[p] > 0]
            ctx = [repr(self.hasher.tok.backend_tokenizer.decode(ids[max(0, p - 6):p + 1], skip_special_tokens=False))[-40:] for p in hits[:4]]
            print(f"R9 {item['name']:<44} n={len(ids):<4} bos_margin={m[0]:+.4f} "
                  f"max_nonbos={max(m[1:]):+.4f} selected_nonbos={len(hits)} docstart={sum(r['docstart'][1:])} "
                  f"[{r['seconds']}s] {ctx}", flush=True)
        self.write("r9", recs)
        self.r9_recs = recs
        self._summarize_margins(recs)

    def _summarize_margins(self, recs):
        self.deltas, self.max_non = {}, {}
        for layer, e in BOS_CHAIN.items():
            key = f"margin_L{layer}"
            bos = [r[key][0] for r in recs]
            non = [v for r in recs for v in r[key][1:]]
            ds = [v for r in recs for v, d in zip(r[key][1:], r["docstart"][1:]) if d]
            gap = min(bos) - max(non)
            self.deltas[layer] = -(max(non) + min(bos)) / 2 if gap > 0 else None
            self.max_non[layer] = max(non)
            print(f"R9 L{layer} E{e}: BOS margin min={min(bos):+.4f} | non-BOS max={max(non):+.4f} "
                  f"selected={sum(v > 0 for v in non)}/{len(non)} | doc-start positions max={max(ds, default=float('nan')):+.4f} "
                  f"(n={len(ds)}) | gap={gap:+.4f} -> delta={self.deltas[layer]}", flush=True)

    def _eval_corpus(self, name: str, deltas: dict, base: dict) -> list[dict]:
        """Corpus NLL / doc-start / BOS selection under a patch, against unpatched per-item records."""
        recs, d_nll, n_tok, ds_base, ds_new, bos_kept, worst = [], 0.0, 0, 0, 0, 0, []
        items = [it for it in self._corpus() if it["name"] in base]
        with bias_patch(self.model, deltas):
            for item in items:
                ids = self.hasher.ids(item["messages"], "chat")
                new, old = self._scan_item(ids), base[item["name"]]
                bos_kept += new["margin_L20"][0] > 0
                dn = sum(new["nll"]) - sum(old["nll"])
                d_nll += dn
                n_tok += len(new["nll"])
                ds_base += sum(old["docstart"][1:])
                ds_new += sum(new["docstart"][1:])
                worst.append((round(dn / max(len(new["nll"]), 1), 4), item["name"]))
                recs.append({"variant": f"patch_{name}", "name": item["name"], "d_nll_sum": dn,
                             "docstart_old": sum(old["docstart"][1:]), "docstart_new": sum(new["docstart"][1:]),
                             "bos_margin_new": new["margin_L20"][0], "top1_new": new["top1"]})
        worst.sort(reverse=True)
        print(f"R11 corpus patch_{name} {deltas}: BOS still selects E{BOS_CHAIN[20]} in {bos_kept}/{len(items)} | "
              f"doc-start positions {ds_base} -> {ds_new} | mean dNLL/token {d_nll / max(n_tok, 1):+.5f} "
              f"over {n_tok} tokens | worst {worst[:3]}", flush=True)
        return recs

    def r11(self):
        """The L20-only patch leaves the targets collapsed (diffusely). Under that patch: where does the
        residual blow up now, what are the L21/L22 margins, and which chain patch restores the targets?"""
        base_patch = parse_patch(self.a.patch) if self.a.patch else {20: {BOS_CHAIN[20]: -2.865145}}
        recs, last_margins, bos_margins = [], {L: [] for L in BOS_CHAIN}, {L: [] for L in BOS_CHAIN}
        with bias_patch(self.model, base_patch):
            for case in TARGETS + CONTROLS[:1]:
                ids = self.ids(case)
                last = len(ids) - 1
                t0 = time.time()
                res = forward_probe(self.model, self.model_mod, ids, route_layers=set(BOS_CHAIN),
                                    decomp_layers=set(range(len(self.model.layers))), decomp_positions=[last])
                r = {"user": case[0], "prefix": case[1], "mode": "chat", "n_tokens": len(ids),
                     "seconds": round(time.time() - t0, 1), "variant": "diag_L20patch", "decomp": res["decomp"]}
                r.update(self.summarize(case[1], res["logits"][last]))
                r["collapse"] = r["argmax"] in COLLAPSE_TOP1 or r["top_mass20"] < 0.7
                margins = {}
                for layer, e in BOS_CHAIN.items():
                    sel = res["routes"][layer]
                    others = torch.cat([sel[:, :e], sel[:, e + 1:]], 1)
                    m = sel[:, e] - others.topk(self.model.layers[layer].ffn.gate.topk, dim=-1).values[:, -1]
                    margins[layer] = (float(m[0]), float(m[last]))
                    bos_margins[layer].append(float(m[0]))
                    if case in TARGETS:
                        last_margins[layer].append(float(m[last]))
                r["margins"] = {str(k): v for k, v in margins.items()}
                recs.append(r)
                print("R11", self.brief(r), flush=True)
                print("     margins (bos, last): " + " ".join(f"L{k}=({a:+.3f},{b:+.3f})" for k, (a, b) in margins.items()),
                      flush=True)
                for d in res["decomp"]:
                    big = max(d["experts"], key=lambda x: x["out"])
                    grow = d["out_norm"] / max(d["in_norm"], 1e-6)
                    if grow > 2 or big["out"] > 200 or 19 <= d["layer"] <= 23:
                        print(f"     L{d['layer']:<2} in={d['in_norm']:.1f} attn={d['attn_out']:.1f} ffn={d['ffn_out']:.1f} "
                              f"shared={d['shared_out']:.1f} out={d['out_norm']:.1f} x{grow:.1f} | top_expert={big['id']} "
                              f"w={big['w']} out={big['out']:.1f}", flush=True)
        # Deltas that deselect L21/L22 at every target (midpoint to BOS when separable, else just below the max).
        chain_deltas = {}
        for layer in (21, 22):
            mt, mb = max(last_margins[layer]), min(bos_margins[layer])
            chain_deltas[layer] = -(mt + mb) / 2 if mb > mt else -mt - 1e-3
            print(f"R11 L{layer} E{BOS_CHAIN[layer]} under L20 patch: targets max={mt:+.4f} BOS min={mb:+.4f} "
                  f"-> delta={chain_deltas[layer]:+.4f} ({'separable' if mb > mt else 'NOT separable'})", flush=True)
        merge = lambda *ds: {L: dict(e) for d in ds for L, e in d.items()}
        variants = [
            ("L20+L21", merge(base_patch, {21: {BOS_CHAIN[21]: chain_deltas[21]}})),
            ("L20+L21+L22", merge(base_patch, {21: {BOS_CHAIN[21]: chain_deltas[21]}, 22: {BOS_CHAIN[22]: chain_deltas[22]}})),
            ("L20+L22", merge(base_patch, {22: {BOS_CHAIN[22]: chain_deltas[22]}})),
            ("all_off", {L: {e: -1e3} for L, e in BOS_CHAIN.items()}),
        ]
        good = []
        for name, deltas in variants:
            n_ok = 0
            with bias_patch(self.model, deltas):
                for case in TARGETS + CONTROLS:
                    r = self.run_case(case)
                    r["variant"] = f"patch_{name}"
                    recs.append(r)
                    n_ok += (case in TARGETS) and not r["collapse"]
                    print("R11", self.brief(r), flush=True)
            print(f"R11 patch_{name} {deltas}: targets ok {n_ok}/{len(TARGETS)}", flush=True)
            if n_ok == len(TARGETS) and name != "all_off":
                good.append((name, deltas))
        self.write("r11", recs)
        base = {}
        r9_path = self.out / f"r9_{self.a.version}.jsonl"
        for line in r9_path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            base[rec["name"]] = rec
        for name, deltas in good[:2]:
            self.write("r11", self._eval_corpus(name, deltas, base))
        if not good:
            print("R11 no partial-chain patch restores all targets; corpus evaluation skipped", flush=True)

    @staticmethod
    def _projector(direction: torch.Tensor):
        """Edit that removes `direction` (unit, over the flattened hc x dim residual) at every position but BOS."""
        def fn(h):
            h = h.clone()
            v = h[0, 1:].reshape(h.size(1) - 1, -1).float()
            v = v - (v @ direction).unsqueeze(1) * direction
            h[0, 1:] = v.reshape(h[0, 1:].shape).to(h.dtype)
            return h
        return fn

    def r12(self):
        """Direction ablation upstream of the BOS circuit. Directions per layer: the BOS residual itself, and the
        mean difference target - control (fit on 3 pairs; 'Thanks' / 'How do' targets are held out).
        The projection is applied at every non-BOS position, so the same edit can be evaluated on the corpus."""
        layers = [15, 17, 18, 19]
        fit_t, fit_c = TARGETS[:3], CONTROLS[:3]
        kept = {}
        for case in fit_t + fit_c:
            ids = self.ids(case)
            res = forward_probe(self.model, self.model_mod, ids, keep_layers=set(layers), keep_positions=[0, len(ids) - 1])
            kept[case] = res["kept"]
        dirs = {}
        for L in layers:
            bos = torch.stack([kept[c][L][0] for c in fit_t + fit_c]).mean(0)
            diff = torch.stack([kept[c][L][1] for c in fit_t]).mean(0) - torch.stack([kept[c][L][1] for c in fit_c]).mean(0)
            dirs[("bos", L)] = bos / bos.norm()
            dirs[("diff", L)] = diff / diff.norm()
            cos = float(torch.nn.functional.cosine_similarity(bos, diff, dim=0))
            proj_t = [float(kept[c][L][1] @ dirs[("bos", L)]) for c in fit_t]
            proj_c = [float(kept[c][L][1] @ dirs[("bos", L)]) for c in fit_c]
            print(f"R12 L{L}: cos(bos_dir, diff_dir)={cos:+.3f} | last-pos projection on bos_dir: targets "
                  f"{[round(x, 1) for x in proj_t]} controls {[round(x, 1) for x in proj_c]}", flush=True)
        recs = []
        cases = TARGETS + CONTROLS
        variants = [("baseline", None)] + [(f"{kind}_L{L}", {L: self._projector(d)}) for (kind, L), d in dirs.items()]
        good = []
        for name, edits in variants:
            n_ok, n_ctrl = 0, 0
            for case in cases:
                r = self.run_case(case, edits=edits)
                r["variant"] = f"ablate_{name}"
                recs.append(r)
                n_ok += (case in TARGETS) and not r["collapse"]
                n_ctrl += (case in CONTROLS) and not r["collapse"]
                print("R12", self.brief(r), flush=True)
            print(f"R12 ablate_{name}: targets ok {n_ok}/{len(TARGETS)} | controls ok {n_ctrl}/{len(CONTROLS)}", flush=True)
            if edits and n_ok == len(TARGETS) and n_ctrl == len(CONTROLS):
                good.append((n_ok, name, edits))
        self.write("r12", recs)
        base = {}
        for line in (self.out / f"r9_{self.a.version}.jsonl").read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            base[rec["name"]] = rec
        # Prefer the data-free BOS direction, then the earliest layer.
        good.sort(key=lambda g: (not g[1].startswith("bos"), int(g[1].split("_L")[1])))
        for _, name, edits in good[:2]:
            out, d_nll, n_tok, ds_base, ds_new, worst = [], 0.0, 0, 0, 0, []
            for item in self._corpus():
                if item["name"] not in base:
                    continue
                ids = self.hasher.ids(item["messages"], "chat")
                new, old = self._scan_item(ids, edits), base[item["name"]]
                dn = sum(new["nll"]) - sum(old["nll"])
                d_nll += dn
                n_tok += len(new["nll"])
                ds_base += sum(old["docstart"][1:])
                ds_new += sum(new["docstart"][1:])
                worst.append((round(dn / max(len(new["nll"]), 1), 4), item["name"]))
                out.append({"variant": f"ablate_{name}", "name": item["name"], "d_nll_sum": dn,
                            "docstart_old": sum(old["docstart"][1:]), "docstart_new": sum(new["docstart"][1:]),
                            "top1_new": new["top1"]})
            worst.sort(reverse=True)
            print(f"R12 corpus ablate_{name}: doc-start positions {ds_base} -> {ds_new} | mean dNLL/token "
                  f"{d_nll / max(n_tok, 1):+.5f} over {n_tok} tokens | worst {worst[:3]}", flush=True)
            self.write("r12", out)
        if not good:
            print("R12 no single-layer ablation restores all targets with controls intact; corpus skipped", flush=True)

    def _fit_diff_dirs(self, layers: list[int]) -> dict:
        """Unit mean-difference directions (targets - controls, last position) per layer, as in r12."""
        fit_t, fit_c = TARGETS[:3], CONTROLS[:3]
        kept = {}
        for case in fit_t + fit_c:
            ids = self.ids(case)
            kept[case] = forward_probe(self.model, self.model_mod, ids, keep_layers=set(layers),
                                       keep_positions=[len(ids) - 1])["kept"]
        dirs = {}
        for L in layers:
            diff = torch.stack([kept[c][L][0] for c in fit_t]).mean(0) - torch.stack([kept[c][L][0] for c in fit_c]).mean(0)
            dirs[L] = diff / diff.norm()
        return dirs

    @staticmethod
    def _projector_all(direction: torch.Tensor):
        """Like _projector but at every position including BOS (what a weight-folded edit would do)."""
        def fn(h):
            v = h[0].reshape(h.size(1), -1).float()
            v = v - (v @ direction).unsqueeze(1) * direction
            return v.reshape(h.shape).to(h.dtype)
        return fn

    def _zscan(self, edits) -> tuple[int, int, list]:
        """The z experiment (every word boundary of natural replies) under an edit; returns collapse counts."""
        from pov.scan import REPLIES, boundaries
        n_col, n_tot, hits = 0, 0, []
        for user, reply in REPLIES:
            full = self.ids((user, reply))
            positions = {}
            for p in boundaries(reply):
                ids = self.ids((user, p))
                if full[:len(ids)] == ids:
                    positions[len(ids) - 1] = p
            logits = forward_probe(self.model, self.model_mod, full, edits=edits)["logits"].float()
            for pos, prefix in sorted(positions.items()):
                probs = torch.softmax(logits[pos], -1)
                top = torch.topk(probs, 20)
                top1 = self.piece(int(top.indices[0]))
                n_tot += 1
                if top1 in COLLAPSE_TOP1 or float(top.values.sum()) < 0.7:
                    n_col += 1
                    hits.append((user, prefix[-30:], top1, round(float(top.values.sum()), 3)))
        return n_col, n_tot, hits

    def r13(self):
        """Generalisation of the r12 fix: z scan (held-out boundaries), thinking mode, and whether the projection
        still works when applied at BOS too (a precondition for folding it into the weights)."""
        layers = [15, 17]
        dirs = self._fit_diff_dirs(layers)
        torch.save({L: d.clone() for L, d in dirs.items()}, self.out / f"diff_dirs_{self.a.version}.pt")
        print(f"R13 saved directions for layers {layers} -> diff_dirs_{self.a.version}.pt", flush=True)
        variants = [("baseline", None),
                    ("diff_L15", {15: self._projector(dirs[15])}),
                    ("diff_L15_all", {15: self._projector_all(dirs[15])}),
                    ("diff_L17_all", {17: self._projector_all(dirs[17])})]
        recs = []
        for name, edits in variants:
            n_ok, n_ctrl = 0, 0
            for case in TARGETS + CONTROLS:
                r = self.run_case(case, edits=edits)
                r["variant"] = f"r13_{name}"
                recs.append(r)
                n_ok += (case in TARGETS) and not r["collapse"]
                n_ctrl += (case in CONTROLS) and not r["collapse"]
                print("R13", self.brief(r), flush=True)
            n_think = 0
            for case in CORE:
                r = self.run_case(case, "thinking", edits=edits)
                r["variant"] = f"r13_{name}"
                recs.append(r)
                n_think += r["collapse"]
                print("R13", self.brief(r), flush=True)
            t0 = time.time()
            n_col, n_tot, hits = self._zscan(edits)
            recs.append({"variant": f"r13_{name}", "kind": "zscan", "collapsed": n_col, "total": n_tot, "hits": hits})
            print(f"R13 {name}: targets ok {n_ok}/{len(TARGETS)} | controls ok {n_ctrl}/{len(CONTROLS)} | thinking "
                  f"collapsed {n_think}/{len(CORE)} | z scan collapsed {n_col}/{n_tot} [{time.time() - t0:.0f}s] {hits}",
                  flush=True)
        self.write("r13", recs)

    @staticmethod
    def _subspace_projector(basis: torch.Tensor):
        """Remove the span of the rows of `basis` ([k, D], orthonormal) at every position."""
        def fn(h):
            v = h[0].reshape(h.size(1), -1).float()
            v = v - (v @ basis.T) @ basis
            return v.reshape(h.shape).to(h.dtype)
        return fn

    def r14(self):
        """Thinking mode still collapses under the chat direction. Fit a thinking-mode direction at L15, combine it
        with the chat direction into a rank-2 subspace, and re-run every check plus the corpus NLL."""
        L = 15
        chat_dir = self._fit_diff_dirs([L])[L]
        kept, collapsed, recs = {}, {}, []
        for case in TARGETS + CONTROLS:
            ids = self.ids(case, "thinking")
            t0 = time.time()
            res = forward_probe(self.model, self.model_mod, ids, keep_layers={L}, keep_positions=[len(ids) - 1])
            r = {"user": case[0], "prefix": case[1], "mode": "thinking", "n_tokens": len(ids),
                 "seconds": round(time.time() - t0, 1), "variant": "r14_baseline"}
            r.update(self.summarize(case[1], res["logits"][-1]))
            r["collapse"] = r["argmax"] in COLLAPSE_TOP1 or r["top_mass20"] < 0.7
            kept[case], collapsed[case] = res["kept"][L][0], r["collapse"]
            recs.append(r)
            print("R14", self.brief(r), flush=True)
        col = [c for c in TARGETS + CONTROLS if collapsed[c]]
        ok = [c for c in TARGETS + CONTROLS if not collapsed[c]]
        print(f"R14 thinking baseline: collapsed {len(col)}/{len(TARGETS + CONTROLS)}", flush=True)
        if not col or not ok:
            self.write("r14", recs)
            print("R14 cannot fit a thinking direction (need both collapsed and healthy cases)", flush=True)
            return
        think = torch.stack([kept[c] for c in col]).mean(0) - torch.stack([kept[c] for c in ok]).mean(0)
        think_dir = think / think.norm()
        cos = float(think_dir @ chat_dir)
        q, _ = torch.linalg.qr(torch.stack([chat_dir, think_dir]).T)
        basis = q.T.contiguous()
        torch.save({"layer": L, "chat": chat_dir, "thinking": think_dir, "basis": basis},
                   self.out / f"subspace_L{L}_{self.a.version}.pt")
        print(f"R14 cos(chat_dir, thinking_dir)={cos:+.3f}; saved subspace_L{L}_{self.a.version}.pt", flush=True)
        variants = [("think_L15_all", {L: self._projector_all(think_dir)}),
                    ("rank2_L15_all", {L: self._subspace_projector(basis)})]
        best = None
        for name, edits in variants:
            n = {"chat_t": 0, "chat_c": 0, "think_t": 0, "think_c": 0}
            for mode in ("chat", "thinking"):
                for case in TARGETS + CONTROLS:
                    r = self.run_case(case, mode, edits=edits)
                    r["variant"] = f"r14_{name}"
                    recs.append(r)
                    key = ("chat" if mode == "chat" else "think") + ("_t" if case in TARGETS else "_c")
                    n[key] += not r["collapse"]
                    print("R14", self.brief(r), flush=True)
            n_col, n_tot, hits = self._zscan(edits)
            recs.append({"variant": f"r14_{name}", "kind": "zscan", "collapsed": n_col, "total": n_tot, "hits": hits})
            print(f"R14 {name}: chat targets ok {n['chat_t']}/5 controls ok {n['chat_c']}/5 | thinking targets ok "
                  f"{n['think_t']}/5 controls ok {n['think_c']}/5 | z scan collapsed {n_col}/{n_tot} {hits}", flush=True)
            if name.startswith("rank2"):
                best = (name, edits)
        self.write("r14", recs)
        base = {}
        for line in (self.out / f"r9_{self.a.version}.jsonl").read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            base[rec["name"]] = rec
        name, edits = best
        out, d_nll, n_tok, ds_base, ds_new, worst = [], 0.0, 0, 0, 0, []
        for item in self._corpus():
            if item["name"] not in base:
                continue
            ids = self.hasher.ids(item["messages"], "chat")
            new, old = self._scan_item(ids, edits), base[item["name"]]
            dn = sum(new["nll"]) - sum(old["nll"])
            d_nll += dn
            n_tok += len(new["nll"])
            ds_base += sum(old["docstart"][1:])
            ds_new += sum(new["docstart"][1:])
            worst.append((round(dn / max(len(new["nll"]), 1), 4), item["name"]))
            out.append({"variant": f"r14_{name}", "name": item["name"], "d_nll_sum": dn,
                        "docstart_old": sum(old["docstart"][1:]), "docstart_new": sum(new["docstart"][1:]),
                        "nll_new": new["nll"], "top1_new": new["top1"]})
        worst.sort(reverse=True)
        print(f"R14 corpus {name}: doc-start positions {ds_base} -> {ds_new} | mean dNLL/token "
              f"{d_nll / max(n_tok, 1):+.5f} over {n_tok} tokens | worst {worst[:3]}", flush=True)
        self.write("r14", out)

    def r10(self):
        """Evaluate in-memory bias patches (never written to disk): collapse cases, BOS, corpus NLL and doc-start."""
        if not getattr(self, "r9_recs", None):
            self.r9()
        variants = []
        if self.deltas.get(20) is not None:
            variants.append(("L20", {20: {BOS_CHAIN[20]: self.deltas[20]}}))
            if all(self.deltas.get(L) is not None for L in BOS_CHAIN):
                variants.append(("chain", {L: {e: self.deltas[L]} for L, e in BOS_CHAIN.items()}))
        else:
            # Not separable: deselect every non-BOS hit (BOS may lose it too), and disable E180 outright.
            variants.append(("L20_nonbos", {20: {BOS_CHAIN[20]: -self.max_non[20] - 1e-3}}))
            variants.append(("L20_off", {20: {BOS_CHAIN[20]: -1e3}}))
        if self.a.patch:
            variants.append(("manual", parse_patch(self.a.patch)))
        base = {r["name"]: r for r in self.r9_recs}
        items = [it for it in self._corpus() if it["name"] in base]
        recs = []
        for name, deltas in variants:
            with bias_patch(self.model, deltas):
                for case in TARGETS + CONTROLS:
                    r = self.run_case(case)
                    r["variant"] = f"patch_{name}"
                    recs.append(r)
                    print("R10", self.brief(r), flush=True)
                d_nll, n_tok, ds_base, ds_new, bos_kept = 0.0, 0, 0, 0, 0
                worst = []
                for item in items:
                    ids = self.hasher.ids(item["messages"], "chat")
                    new, old = self._scan_item(ids), base[item["name"]]
                    bos_kept += new["margin_L20"][0] > 0
                    dn = sum(new["nll"]) - sum(old["nll"])
                    d_nll += dn
                    n_tok += len(new["nll"])
                    ds_base += sum(old["docstart"][1:])
                    ds_new += sum(new["docstart"][1:])
                    worst.append((dn / max(len(new["nll"]), 1), item["name"]))
                    recs.append({"variant": f"patch_{name}", "name": item["name"], "d_nll_sum": dn,
                                 "docstart_old": sum(old["docstart"][1:]), "docstart_new": sum(new["docstart"][1:]),
                                 "bos_margin_new": new["margin_L20"][0]})
                worst.sort(reverse=True)
                print(f"R10 patch_{name} {deltas}: BOS still selects E{BOS_CHAIN[20]} in {bos_kept}/{len(items)} | "
                      f"doc-start positions {ds_base} -> {ds_new} | mean dNLL/token {d_nll / max(n_tok, 1):+.5f} "
                      f"over {n_tok} tokens | worst {worst[:3]}", flush=True)
        self.write("r10", recs)

    def _other_source(self, shard: str) -> Source:
        return Source(self.other, shard, self.a.other_shards, "ms")

    def _swap_engram_rows(self, layer: int, rows: list[int]):
        """Write the other release's rows into the loaded table; returns a restore closure."""
        eng = self.model.layers[layer].engram.embed
        src = self._other_source(SHARD_OF_ENGRAM[layer])
        w_name, s_name = f"layers.{layer}.engram.embed.weight", f"layers.{layer}.engram.embed.scale"
        saved = []
        for r in sorted(set(rows)):
            saved.append((r, eng.weight.data[r].clone(), eng.scale.data[r].clone()))
            w = torch.frombuffer(bytearray(src.read_rows(w_name, r, 1)), dtype=torch.uint8).view(torch.float8_e4m3fn)
            s = torch.frombuffer(bytearray(src.read_rows(s_name, r, 1)), dtype=torch.uint8).view(torch.float8_e8m0fnu)
            eng.weight.data[r] = w
            eng.scale.data[r] = s

        def restore():
            for r, w, s in saved:
                eng.weight.data[r] = w
                eng.scale.data[r] = s
        return restore

    def r4(self):
        recs = []
        for case in TARGETS[:3] + CONTROLS[:1]:
            h = self.hasher.hashes(self.ids(case))[-1]  # [2, 24]
            for variant, layers in [("baseline", ()), ("swap_rows_L1", (1,)), ("swap_rows_L14", (14,)),
                                    ("swap_rows_both", (1, 14))]:
                restores = [self._swap_engram_rows(L, h[(1, 14).index(L)].tolist()) for L in layers]
                try:
                    r = self.run_case(case)
                finally:
                    for fn in restores:
                        fn()
                r["variant"] = f"{variant}<-{self.other}" if layers else variant
                recs.append(r)
                print("R4", self.brief(r), flush=True)
        self.write("r4", recs)

    def r5(self):
        recs = []
        src = self._other_source(EMBED_SHARD)
        info = src.info("embed.weight")
        emb = self.model.embed.weight
        for case in TARGETS[:3] + CONTROLS[:1]:
            ids = self.ids(case)
            swap_ids = sorted(set(ids[-3:]))  # "How"/"can" and the token before
            saved = {i: emb.data[i].clone() for i in swap_ids}
            rows = {i: decode(src.read_rows("embed.weight", i, 1), info["dtype"], info["shape"][1:]) for i in swap_ids}
            for variant in ("baseline", f"swap_embed_last3<-{self.other}"):
                if variant != "baseline":
                    for i in swap_ids:
                        emb.data[i] = rows[i].reshape(-1).to(emb.dtype)
                try:
                    r = self.run_case(case)
                finally:
                    for i in swap_ids:
                        emb.data[i] = saved[i]
                r["variant"] = variant
                recs.append(r)
                print("R5", self.brief(r), flush=True)
        self.write("r5", recs)

    def prof(self):
        """Profile one forward of the first target case (after a warm-up that fills the fp8 cache)."""
        from torch.profiler import ProfilerActivity, profile
        ids = self.ids(TARGETS[0])
        t0 = time.time()
        forward_probe(self.model, self.model_mod, ids)
        print(f"PROF warm-up forward {time.time() - t0:.1f}s ({len(ids)} tokens)", flush=True)
        t0 = time.time()
        with profile(activities=[ProfilerActivity.CPU], record_shapes=False) as p:
            forward_probe(self.model, self.model_mod, ids)
        print(f"PROF profiled forward {time.time() - t0:.1f}s", flush=True)
        table = p.key_averages().table(sort_by="self_cpu_time_total", row_limit=25)
        print(table, flush=True)
        (self.out / f"prof_{self.a.version}.txt").write_text(table, encoding="utf-8")

    def z(self):
        """Local collapse scan: one forward per reply, next-token distribution at every word boundary."""
        from pov.scan import REPLIES, boundaries
        recs = []
        for user, reply in REPLIES:
            full = self.ids((user, reply))
            positions = {}
            for p in boundaries(reply):
                ids = self.ids((user, p))
                if full[:len(ids)] == ids:  # the boundary is also a token boundary of the full reply
                    positions[len(ids) - 1] = p
            t0 = time.time()
            logits = forward_probe(self.model, self.model_mod, full)["logits"]
            secs = time.time() - t0
            n_col = 0
            for pos, prefix in sorted(positions.items()):
                r = {"user": user, "prefix": prefix, "mode": "chat", "n_tokens": pos + 1, "seconds": round(secs, 1),
                     "variant": "scan"}
                r.update(self.summarize(prefix, logits[pos]))
                r["collapse"] = r["argmax"] in COLLAPSE_TOP1 or r["top_mass20"] < 0.7
                n_col += r["collapse"]
                recs.append(r)
                if r["collapse"]:
                    print("Z", self.brief(r), flush=True)
            print(f"Z reply user={user!r}: {len(full)} tokens, {len(positions)} boundaries, {n_col} collapsed, "
                  f"{secs:.0f}s", flush=True)
        self.write("z", recs)

    def r6(self):
        recs = []
        for case in CORE + [TARGETS[3], CONTROLS[1]]:
            kernel_cpu.ATTN_LOG = []
            try:
                r = self.run_case(case)
            finally:
                log, kernel_cpu.ATTN_LOG = kernel_cpu.ATTN_LOG, None
            r["variant"] = "attn"
            r["sink_last"] = [float(x["sink"][-1].mean()) for x in log]  # per layer, mean over heads
            r["sink_prev"] = [float(x["sink"][-2].mean()) for x in log]
            r["entropy_last"] = [float(x["entropy"][-1].mean()) for x in log]
            r["sink_last_max_head"] = [float(x["sink"][-1].max()) for x in log]
            recs.append(r)
            print("R6", self.brief(r), flush=True)
            print("     sink(last) per layer:", " ".join(f"{v:.2f}" for v in r["sink_last"]), flush=True)
            print("     sink(prev) per layer:", " ".join(f"{v:.2f}" for v in r["sink_prev"]), flush=True)
        self.write("r6", recs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, choices=["1214", "1017"])
    ap.add_argument("--official", default="weights/official")
    ap.add_argument("--shards", required=True, help="dir with this release's model-*.safetensors")
    ap.add_argument("--other-shards", default=None, help="dir with the other release's shards (R4/R5)")
    ap.add_argument("--exp", default="r1,r2,r6,r3,r4,r5")
    ap.add_argument("--out", default="results/r")
    ap.add_argument("--max-seq-len", type=int, default=512)
    ap.add_argument("--threads", type=int, default=52)
    ap.add_argument("--reference-kernels", action="store_true", help="plain kernels, no fp8 weight cache")
    ap.add_argument("--patch", default=None, help="extra in-memory router-bias patch for r10, e.g. 20:180:-0.05")
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    kernel_cpu.FAST = not a.reference_kernels
    runner = Runner(a)
    for e in a.exp.split(","):
        t0 = time.time()
        getattr(runner, e)()
        print(f"== {e} done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
