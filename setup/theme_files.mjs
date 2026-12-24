// Draft themes through the Admin API (the stored `shopify store auth` session, see lib.mjs). Never publishes.
//   node setup/theme_files.mjs duplicate "<new name>"                 copies the Lumiryaa theme, prints the new id
//   node setup/theme_files.mjs diff <themeId> <folder> <list.json>     writes the files that differ from the theme to list.json
//   node setup/theme_files.mjs push <themeId> <folder> <list.json>     uploads the files named in list.json from folder
// <themeId> is the number from the admin URL. Whichever theme is live at that moment is refused unless LUM_ALLOW_LIVE=1
// (asked from the store each time: on 23 Dec 2026 the live one was Countdown, not Lumiryaa).
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, extname } from 'node:path';
import { gql } from './lib.mjs';

const BASE = '192910295318';   // Lumiryaa, the full site the others are copied from
const [cmd, a, b, c] = process.argv.slice(2);
const gid = id => 'gid://shopify/OnlineStoreTheme/' + String(id).replace(/\D/g, '');

if (cmd === 'duplicate') {
  const r = gql(`mutation themeDuplicate($id: ID!, $name: String) { themeDuplicate(id: $id, name: $name) { newTheme { id name role } userErrors { code field message } } }`, { id: gid(BASE), name: a });
  const d = r.themeDuplicate;
  if (d.userErrors.length) { console.error(JSON.stringify(d.userErrors)); process.exit(1); }
  console.log(JSON.stringify(d.newTheme));
} else if (cmd === 'diff') {
  // compares every file in <folder> with the theme and writes the ones that differ to <list.json>, ready for push
  const have = {}; let after = null;
  do {
    const f = gql(`query themeChecksums($id: ID!, $after: String) { theme(id: $id) { files(first: 250, after: $after) { nodes { filename checksumMd5 } pageInfo { hasNextPage endCursor } } } }`, { id: gid(a), after }, { mutate: false }).theme.files;
    for (const n of f.nodes) have[n.filename] = n.checksumMd5;
    after = f.pageInfo.hasNextPage ? f.pageInfo.endCursor : null;
  } while (after);
  const out = [], local = new Set();
  for (const d of ['assets', 'blocks', 'config', 'layout', 'locales', 'sections', 'snippets', 'templates', 'templates/customers']) {
    let names = []; try { names = readdirSync(join(b, d), { withFileTypes: true }); } catch { continue; }
    for (const n of names) {
      if (!n.isFile()) continue;
      const k = `${d}/${n.name}`; local.add(k);
      if (k === 'config/settings_data.json') continue;   // edited in the store
      if (createHash('md5').update(readFileSync(join(b, k))).digest('hex') !== have[k]) out.push(k);
    }
  }
  writeFileSync(c, JSON.stringify(out, null, 1));
  console.log(`${out.length} to send:\n ` + out.join('\n '));
  console.log('Only in the store: ' + Object.keys(have).filter(k => !local.has(k)).join(', '));
} else if (cmd === 'push') {
  // the live theme only when the user has asked for a live change, and only with LUM_ALLOW_LIVE=1 set for that one run
  const t = gql(`query themeRole($id: ID!) { theme(id: $id) { name role } }`, { id: gid(a) }, { mutate: false }).theme;
  if (!t) { console.error('No theme with that id.'); process.exit(1); }
  console.log(`${t.name}: ${t.role}`);
  if (t.role === 'MAIN' && process.env.LUM_ALLOW_LIVE !== '1') { console.error('Refusing to write to the live theme.'); process.exit(1); }
  const files = JSON.parse(readFileSync(c, 'utf8'));
  const BIN = new Set(['.webp', '.png', '.jpg', '.jpeg', '.gif', '.woff2', '.woff', '.ico', '.mp4']);
  const batches = []; let cur = [], size = 0;
  for (const f of files) {
    const buf = readFileSync(join(b, f));
    const bin = BIN.has(extname(f).toLowerCase());
    const body = bin ? { type: 'BASE64', value: buf.toString('base64') } : { type: 'TEXT', value: buf.toString('utf8') };
    const n = body.value.length;
    if (cur.length && (cur.length >= 40 || size + n > 3_000_000)) { batches.push(cur); cur = []; size = 0; }
    cur.push({ filename: f, body }); size += n;
  }
  if (cur.length) batches.push(cur);
  let ok = 0, bad = 0;
  for (const batch of batches) {
    const r = gql(`mutation themeFilesUpsert($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) { themeFilesUpsert(themeId: $themeId, files: $files) { upsertedThemeFiles { filename } job { id done } userErrors { filename code message } } }`, { themeId: gid(a), files: batch });
    const d = r.themeFilesUpsert;
    ok += (d.upsertedThemeFiles || []).length;
    for (const e of d.userErrors) { bad++; console.error('  ' + e.filename + ': ' + e.code + ' ' + e.message); }
  }
  console.log(`uploaded ${ok}, failed ${bad}`);
  if (bad) process.exit(1);
} else {
  console.error('usage: duplicate "<name>" | push <themeId> <folder> <list.json>'); process.exit(2);
}
