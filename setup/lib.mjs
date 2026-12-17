// Runs Admin GraphQL against the Lumiryaa store through Shopify CLI (`shopify store execute`),
// reusing the stored `shopify store auth` session. No tokens are handled here.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

// The main store. Set LUM_STORE to run against another one (the earlier staging store was lumiryaa-ynwtu1pn).
export const STORE = process.env.LUM_STORE || 'bbvjit-ng.myshopify.com';
const RUN = join(process.env.APPDATA || '', 'npm', 'node_modules', '@shopify', 'cli', 'bin', 'run.js');

export function gql(query, variables = {}, { mutate = true } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'lumgql-'));
  const q = join(dir, 'q.graphql'), v = join(dir, 'v.json'), o = join(dir, 'o.json');
  writeFileSync(q, query); writeFileSync(v, JSON.stringify(variables));
  const args = [RUN, 'store', 'execute', '--store', STORE, '--query-file', q, '--variable-file', v, '--output-file', o, '--no-input', '--json'];
  if (mutate) args.push('--allow-mutations');
  try {
    execFileSync(process.execPath, args, { stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, SHOPIFY_CLI_AGENT_INFO: 'n:claude-code|v:none|p:anthropic|m:claude-opus-5-5' } });
  } catch (e) {
    const msg = (e.stderr || '').toString() + (e.stdout || '').toString();
    rmSync(dir, { recursive: true, force: true });
    throw new Error('store execute failed: ' + msg.slice(0, 2000));
  }
  const out = JSON.parse(readFileSync(o, 'utf8'));
  rmSync(dir, { recursive: true, force: true });
  return out;
}

// throws if a mutation payload reports userErrors
export function check(payload, name) {
  const ue = payload && (payload.userErrors || payload.mediaUserErrors);
  if (ue && ue.length) throw new Error(name + ': ' + JSON.stringify(ue));
  return payload;
}

// the store's Online Store sales channel, looked up rather than hard-coded (it differs per store)
let _os;
export function onlineStorePublication() {
  if (_os) return _os;
  const q = readFileSync(new URL('./gql/publications.graphql', import.meta.url), 'utf8');
  const p = gql(q, {}, { mutate: false }).publications.nodes.find(n => n.catalog && /online store/i.test(n.catalog.title));
  if (!p) throw new Error('No Online Store sales channel on ' + STORE);
  return (_os = p.id);
}
