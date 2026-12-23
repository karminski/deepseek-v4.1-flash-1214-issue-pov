// Usage: node trace.mjs <seed-N.jsonl> [--reasoning]
// Prints the action timeline of one blind-box episode.
import fs from 'node:fs';

const [file, flag] = process.argv.slice(2);
const showReasoning = flag === '--reasoning';
for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
  if (!line.trim()) continue;
  const ev = JSON.parse(line);
  if (ev.event === 'assistant') {
    if (showReasoning && ev.reasoning) console.log(`  [r${ev.round}] ${ev.reasoning.replace(/\s+/g, ' ').slice(0, 600)}`);
    if (ev.content) console.log(`  [content r${ev.round}] ${JSON.stringify(ev.content).slice(0, 300)}`);
  } else if (ev.event === 'tool') {
    const r = ev.result ?? {};
    const brief = JSON.stringify(r).slice(0, 260);
    console.log(`r${ev.round} ${ev.name}(${JSON.stringify(ev.args)}) -> ${brief}`);
  } else if (ev.event === 'cycle_timeout') {
    console.log('CYCLE_TIMEOUT');
  }
}
