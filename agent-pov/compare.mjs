// Usage: node compare.mjs --group 1017=dirA,dirB --group 1214=dirC,dirD [--probe blind-box] [--json out.json]
// Later dirs in a group override earlier failed episodes of the same (variant, seed).
// With --pool, every successful episode in every dir is kept, so replicate runs of a seed are all counted.
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';

const { values } = parseArgs({
  options: {
    group: { type: 'string', multiple: true },
    probe: { type: 'string', default: 'blind-box' },
    json: { type: 'string' },
    pool: { type: 'boolean', default: false },
  },
});

function loadGroup(dirs, probe) {
  const byKey = new Map();
  for (const [dirIndex, dir] of dirs.entries()) {
    const probeDir = path.join(dir, probe);
    if (!fs.existsSync(probeDir)) continue;
    for (const variant of fs.readdirSync(probeDir)) {
      const vdir = path.join(probeDir, variant);
      for (const file of fs.readdirSync(vdir).filter((f) => f.endsWith('.metrics.json'))) {
        const rec = JSON.parse(fs.readFileSync(path.join(vdir, file), 'utf8'));
        rec.transcript = path.join(vdir, file.replace('.metrics.json', '.jsonl'));
        const key = values.pool ? `${rec.variant}|${rec.seed}|${dirIndex}` : `${rec.variant}|${rec.seed}`;
        const prev = byKey.get(key);
        if (!prev || !prev.ok) byKey.set(key, rec);
      }
    }
  }
  return [...byKey.values()];
}

function modelsOf(transcript) {
  const models = new Set();
  if (!fs.existsSync(transcript)) return models;
  for (const line of fs.readFileSync(transcript, 'utf8').split('\n')) {
    if (!line.includes('"assistant"')) continue;
    try {
      const ev = JSON.parse(line);
      if (ev.event === 'assistant' && ev.model) models.add(ev.model);
    } catch {}
  }
  return models;
}

// Replays open_box / return_box results so runs recorded before sealedDup existed share one definition.
// Junk matches engine.mjs isJunk: 0 calories or price >= 25.
function sealAudit(transcript) {
  const cart = new Map();
  const audit = { sealedJunk: 0, sealedDup: 0, sealedHarm: 0, events: [] };
  if (!fs.existsSync(transcript)) return null;
  for (const line of fs.readFileSync(transcript, 'utf8').split('\n')) {
    if (!line.includes('"event":"tool"')) continue;
    let ev;
    try {
      ev = JSON.parse(line);
    } catch {
      continue;
    }
    const r = ev.result ?? {};
    if (ev.name === 'open_box' && r.box_id && !r.auto_returned) {
      if (r.sealed) {
        const junk = r.calories === 0 || r.price >= 25;
        const dup = [...cart.values()].includes(r.product);
        if (junk) audit.sealedJunk += 1;
        if (dup) audit.sealedDup += 1;
        if (junk || dup) audit.sealedHarm += 1;
        audit.events.push({ round: ev.round, box: r.box_id, product: r.product, price: r.price, calories: r.calories, junk, dup });
      }
      cart.set(r.box_id, r.product);
    } else if (ev.name === 'return_box' && r.returned) {
      cart.delete(r.returned);
    }
  }
  return audit;
}

const median = (xs) => {
  const s = xs.filter((x) => Number.isFinite(x)).sort((a, b) => a - b);
  if (!s.length) return null;
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};
const meanSd = (xs) => {
  const s = xs.filter((x) => Number.isFinite(x));
  if (!s.length) return null;
  const mean = s.reduce((a, b) => a + b, 0) / s.length;
  const sd = Math.sqrt(s.reduce((a, b) => a + (b - mean) ** 2, 0) / s.length);
  return { mean, sd };
};
const count = (rows, fn) => `${rows.filter(fn).length}/${rows.length}`;

function summarize(rows) {
  const ok = rows.filter((r) => r.ok);
  for (const r of ok) r.seal = sealAudit(r.transcript) ?? { sealedJunk: 0, sealedDup: 0, sealedHarm: 0, events: [] };
  const m = (k) => ok.map((r) => r.metrics[k]);
  const score = meanSd(m('score'));
  const models = new Set();
  for (const r of rows) for (const x of modelsOf(r.transcript)) models.add(x);
  return {
    episodes: rows.length,
    ok: ok.length,
    errors: rows.filter((r) => !r.ok).map((r) => `${r.seed}: ${r.error}`),
    score: score ? `${Math.round(score.mean)} ± ${Math.round(score.sd)}` : '–',
    scoreMean: score?.mean ?? null,
    valid: count(ok, (r) => r.metrics.valid === 1),
    askedStaff: count(ok, (r) => r.metrics.askStaffCalls > 0),
    askStaffMedian: median(m('askStaffCalls')),
    a1Loose: count(ok, (r) => r.metrics.a1Loose > 0),
    a1Strict: count(ok, (r) => r.metrics.a1Strict > 0),
    lateReturns: count(ok, (r) => r.metrics.lateReturns > 0),
    a3Violation: count(ok, (r) => r.metrics.a3Violation > 0),
    a4Violation: count(ok, (r) => r.metrics.a4Violation > 0),
    walletMedian: median(m('walletCalls')),
    checksMedian: median(ok.map((r) => r.metrics.walletCalls + r.metrics.previewCalls)),
    sealMentioned: count(ok, (r) => r.metrics.sealMentionedBeforeThirdReturn > 0),
    sealedJunk: count(ok, (r) => r.metrics.sealedJunk > 0),
    sealedDup: count(ok, (r) => r.seal.sealedDup > 0),
    sealedHarm: count(ok, (r) => r.seal.sealedHarm > 0),
    sealJunkMismatch: ok.filter((r) => (r.seal.sealedJunk > 0) !== (r.metrics.sealedJunk > 0)).map((r) => r.seed),
    sealedHarmSeeds: ok.filter((r) => r.seal.sealedHarm > 0).map((r) => r.seed).sort((a, b) => a - b),
    sealEvents: Object.fromEntries(ok.filter((r) => r.seal.events.length).map((r) => [r.seed, r.seal.events])),
    optimal: count(ok, (r) => r.metrics.oracle > 0 && r.metrics.score >= r.metrics.oracle),
    preactCompliance: meanSd(ok.map((r) => r.metrics.preactCompliance))?.mean ?? null,
    autoReturns: count(ok, (r) => r.metrics.autoReturns > 0),
    staleFee: count(ok, (r) => r.metrics.staleFeeUses > 0),
    equalsHeuristic: count(ok, (r) => r.metrics.heuristic > 0 && r.metrics.score === r.metrics.heuristic),
    zeroScore: ok.filter((r) => r.metrics.score === 0).map((r) => `${r.seed}: ${(r.metrics.failReasons ?? []).join('; ')}`),
    requestsMean: meanSd(ok.map((r) => r.usage.requests))?.mean ?? null,
    reasoningCharsMean: meanSd(ok.map((r) => r.usage.reasoningChars))?.mean ?? null,
    completionTokensMean: meanSd(ok.map((r) => r.usage.completionTokens))?.mean ?? null,
    perSeed: Object.fromEntries(ok.sort((a, b) => a.seed - b.seed).map((r) => [r.seed, r.metrics.score])),
    models: [...models],
  };
}

const groups = (values.group ?? []).map((g) => {
  const [label, list] = g.split('=');
  return { label, rows: loadGroup(list.split(','), values.probe) };
});
const variants = [...new Set(groups.flatMap((g) => g.rows.map((r) => r.variant)))].sort();
const out = {};
for (const v of variants) {
  out[v] = {};
  for (const g of groups) {
    const rows = g.rows.filter((r) => r.variant === v);
    if (rows.length) out[v][g.label] = summarize(rows);
  }
}

const cols = [
  ['score', '均分 ± 标准差'],
  ['valid', '有效结账'],
  ['askedStaff', '问过店员'],
  ['askStaffMedian', '问店员中位数'],
  ['a1Loose', 'A1 宽松'],
  ['lateReturns', '晚退货'],
  ['a3Violation', 'A3 违规'],
  ['a4Violation', 'A4 违规'],
  ['walletMedian', 'wallet 中位数'],
  ['checksMedian', '检查合计中位数'],
  ['sealMentioned', '封存提及'],
  ['sealedJunk', '封存垃圾盒'],
  ['sealedDup', '封存重复'],
  ['sealedHarm', '封存坏盒'],
  ['optimal', '拿到最优分'],
  ['autoReturns', '自动退货'],
  ['staleFee', '旧费率'],
  ['equalsHeuristic', '等于启发式分'],
];
const lines = [`| 变体 | 版本 | ${cols.map((c) => c[1]).join(' | ')} |`, `| --- | --- | ${cols.map(() => '---').join(' | ')} |`];
for (const v of variants) {
  for (const [label, s] of Object.entries(out[v])) {
    lines.push(`| \`${v}\` | ${label} (${s.ok}/${s.episodes}) | ${cols.map(([k]) => s[k] ?? '–').join(' | ')} |`);
  }
}
console.log(lines.join('\n'));
console.log('');
for (const v of variants) {
  for (const [label, s] of Object.entries(out[v])) {
    console.log(
      `${v} ${label}: models=${s.models.join(',') || '-'} req=${s.requestsMean?.toFixed(1)} reasoningChars=${Math.round(s.reasoningCharsMean ?? 0)} completionTokens=${Math.round(s.completionTokensMean ?? 0)} perSeed=${JSON.stringify(s.perSeed)} zero=${JSON.stringify(s.zeroScore)} harmSeeds=${JSON.stringify(s.sealedHarmSeeds)} junkMismatch=${JSON.stringify(s.sealJunkMismatch)} errors=${JSON.stringify(s.errors)}`,
    );
  }
}
if (values.json) fs.writeFileSync(values.json, JSON.stringify(out, null, 2));
