// Wraps every frame bundle in a 16-byte header (so Shopify's image CDN serves the bytes untouched),
// uploads them plus the world videos to Shopify Files. Files already there are skipped; nothing is deleted.
import { readFileSync, writeFileSync, mkdirSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { upload } from './upload_files.mjs';
import { gql, check } from './lib.mjs';

const SRC = new URL('../website_source/', import.meta.url).pathname.replace(/^\/([A-Z]:)/, '$1');
const OUT = join(SRC, '..', 'setup', 'media_wrapped');
mkdirSync(OUT, { recursive: true });
const HDR = Buffer.alloc(16); HDR.write('LUMIRYAA-FRAMES1', 'ascii');

const bundles = readdirSync(join(SRC, 'seq')).filter(f => f.endsWith('.webp'));
const videos = readdirSync(join(SRC, 'vid')).filter(f => /^w_.*\.mp4$/.test(f));
const jobs = [];
for (const f of bundles) { const out = join(OUT, f.replace(/\.webp$/, '.lfr')); writeFileSync(out, Buffer.concat([HDR, readFileSync(join(SRC, 'seq', f))])); jobs.push(out); }
for (const f of videos) jobs.push(join(SRC, 'vid', f));

const existing = gql(readFileSync(new URL('./gql/files_query.graphql', import.meta.url), 'utf8'), { q: 'media_type:GenericFile' }, { mutate: false }).files.nodes;
const have = new Set(existing.map(n => (n.url || '').split('/').pop().split('?')[0]));
for (const p of jobs) {
  const name = p.split(/[\/]/).pop();
  if (have.has(name)) { console.log('SKIP (already there)', name); continue; }
  try { const f = await upload(p); console.log('OK', name, f.id); } catch (e) { console.log('FAIL', name, e.message.slice(0, 300)); }
}
console.log('DONE');
