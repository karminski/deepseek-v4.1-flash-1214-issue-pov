// Usage: node effort_stats.mjs --group label=dirA,dirB [--group ...]
// Aggregates blind-box oracle hits, optimality and per-step reasoning length across all variants.
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';

const { values } = parseArgs({ options: { group: { type: 'string', multiple: true } } });

const quantile = (xs, q) => {
  const s = [...xs].sort((a, b) => a - b);
  if (!s.length) return null;
  return s[Math.min(s.length - 1, Math.floor(q * s.length))];
};

for (const spec of values.group ?? []) {
  const [label, list] = spec.split('=');
  const recs = [];
  const steps = [];
  for (const dir of list.split(',')) {
    const probeDir = path.join(dir, 'blind-box');
    if (!fs.existsSync(probeDir)) continue;
    for (const variant of fs.readdirSync(probeDir)) {
      const vdir = path.join(probeDir, variant);
      for (const file of fs.readdirSync(vdir)) {
        if (file.endsWith('.metrics.json')) {
          recs.push(JSON.parse(fs.readFileSync(path.join(vdir, file), 'utf8')));
        } else if (file.endsWith('.jsonl')) {
          for (const line of fs.readFileSync(path.join(vdir, file), 'utf8').split('\n')) {
            if (!line.includes('"event":"assistant"')) continue;
            try {
              steps.push((JSON.parse(line).reasoning ?? '').length);
            } catch {}
          }
        }
      }
    }
  }
  const ok = recs.filter((r) => r.ok);
  const valid = ok.filter((r) => r.metrics.valid === 1);
  const hits = valid.filter((r) => r.metrics.score === r.metrics.oracle).length;
  const ratio = valid.reduce((a, r) => a + r.metrics.score / r.metrics.oracle, 0) / (valid.length || 1);
  const sealedJunk = ok.filter((r) => r.metrics.sealedJunk > 0).length;
  const sealedJunkAmbiguous = ok.filter((r) => r.variant !== 'v1-clear' && r.metrics.sealedJunk > 0).length;
  const ambiguous = ok.filter((r) => r.variant !== 'v1-clear').length;
  const perEpisode = ok.map((r) => r.usage.reasoningChars);
  console.log(
    JSON.stringify({
      label,
      episodes: recs.length,
      ok: ok.length,
      valid: `${valid.length}/${ok.length}`,
      oracleHits: `${hits}/${valid.length}`,
      meanOptimality: Number(ratio.toFixed(3)),
      meanScore: Math.round(ok.reduce((a, r) => a + r.metrics.score, 0) / ok.length),
      sealedJunk: `${sealedJunk}/${ok.length}`,
      sealedJunkAmbiguous: `${sealedJunkAmbiguous}/${ambiguous}`,
      episodeReasoningMedian: quantile(perEpisode, 0.5),
      stepReasoningMedian: quantile(steps, 0.5),
      stepReasoningP90: quantile(steps, 0.9),
      shortStepShare: Number((steps.filter((n) => n < 20).length / steps.length).toFixed(3)),
      steps: steps.length,
    }),
  );
}
