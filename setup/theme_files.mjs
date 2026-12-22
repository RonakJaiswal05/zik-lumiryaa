// Draft themes through the Admin API (the stored `shopify store auth` session, see lib.mjs). Never publishes.
//   node setup/theme_files.mjs duplicate "<new name>"                 copies the live Lumiryaa theme, prints the new id
//   node setup/theme_files.mjs push <themeId> <folder> <list.json>     uploads the files named in list.json from folder
// <themeId> is the number from the admin URL. The live theme (192910295318) is refused unless LUM_ALLOW_LIVE=1.
import { readFileSync } from 'node:fs';
import { join, extname } from 'node:path';
import { gql } from './lib.mjs';

const LIVE = '192910295318';
const [cmd, a, b, c] = process.argv.slice(2);
const gid = id => 'gid://shopify/OnlineStoreTheme/' + String(id).replace(/\D/g, '');

if (cmd === 'duplicate') {
  const r = gql(`mutation themeDuplicate($id: ID!, $name: String) { themeDuplicate(id: $id, name: $name) { newTheme { id name role } userErrors { code field message } } }`, { id: gid(LIVE), name: a });
  const d = r.themeDuplicate;
  if (d.userErrors.length) { console.error(JSON.stringify(d.userErrors)); process.exit(1); }
  console.log(JSON.stringify(d.newTheme));
} else if (cmd === 'push') {
  // the live theme only when the user has asked for a live change, and only with LUM_ALLOW_LIVE=1 set for that one run
  if (String(a).replace(/\D/g, '') === LIVE && process.env.LUM_ALLOW_LIVE !== '1') { console.error('Refusing to write to the live theme.'); process.exit(1); }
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
