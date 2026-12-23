import fs from 'node:fs';
import path from 'node:path';
import { modelConfigFromEnv, parseEnvFile } from './env.mjs';
import { ROOT } from './registry.mjs';

const envPath = path.join(ROOT, '..', '.env');
const config = modelConfigFromEnv(parseEnvFile(envPath));

function redact(value, secret) {
  if (!secret || value == null) return value;
  if (typeof value === 'string') return value.includes(secret) ? value.split(secret).join('[REDACTED]') : value;
  if (Array.isArray(value)) return value.map((item) => redact(item, secret));
  if (typeof value === 'object') {
    const out = {};
    for (const [key, item] of Object.entries(value)) out[key] = redact(item, secret);
    return out;
  }
  return value;
}

const body = {
  model: config.model,
  messages: [{ role: 'user', content: 'Hi' }],
  temperature: 0,
  max_tokens: 60,
};

const raw = [];
for (let i = 1; i <= 5; i += 1) {
  let safe;
  try {
    const response = await fetch(`${config.baseURL}/chat/completions`, {
      method: 'POST',
      headers: {
        'content-type': 'application/json',
        authorization: `Bearer ${config.apiKey}`,
      },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(config.timeoutMs),
    });
    const text = await response.text();
    let json;
    try {
      json = JSON.parse(text);
    } catch {
      json = { error: 'invalid_json', status: response.status, body: text.slice(0, 2000) };
    }
    if (!response.ok && json && json.error === undefined) {
      json = { error: `HTTP ${response.status}`, status: response.status, body: json };
    }
    safe = redact(json, config.apiKey);
  } catch (error) {
    safe = { error: redact(String(error?.message ?? error), config.apiKey) };
  }
  raw.push(safe);
  const choice = safe.choices?.[0] ?? {};
  const content = choice.message?.content ?? null;
  const err = safe.error === undefined ? '' : ` error=${JSON.stringify(safe.error)}`;
  console.log(
    `${i} model=${safe.model ?? null} finish_reason=${choice.finish_reason ?? null} content=${JSON.stringify(content)}${err}`,
  );
}

const stamp = new Date().toISOString().replace(/:/g, '-');
const outDir = path.join(ROOT, '..', 'results', 'agent-pov');
fs.mkdirSync(outDir, { recursive: true });
const outPath = path.join(outDir, `preflight-${stamp}.json`);
fs.writeFileSync(outPath, `${JSON.stringify(raw, null, 2)}\n`);
console.log(outPath);
