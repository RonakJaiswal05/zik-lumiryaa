// Uploads the homepage/product frame bundles and videos to Shopify Files (generic files keep their names,
// so the theme can reach them with the file_url filter). Usage: node upload_files.mjs <path> [<path>...]
import { readFileSync, statSync } from 'node:fs';
import { basename } from 'node:path';
import { gql, check } from './lib.mjs';

const Q_STAGE = readFileSync(new URL('./gql/staged_upload.graphql', import.meta.url), 'utf8');
const Q_CREATE = readFileSync(new URL('./gql/file_create.graphql', import.meta.url), 'utf8');
const MIME = { webp: 'image/webp', mp4: 'video/mp4', json: 'application/json', bin: 'application/octet-stream' };

export async function upload(path, asName) {
  const name = asName || basename(path), ext = name.split('.').pop(), size = statSync(path).size;
  const mime = MIME[ext] || 'application/octet-stream';
  const st = check(gql(Q_STAGE, { input: [{ filename: name, mimeType: mime, resource: 'FILE', httpMethod: 'POST', fileSize: String(size) }] }).stagedUploadsCreate, 'stagedUploadsCreate');
  const t = st.stagedTargets[0];
  const form = new FormData();
  t.parameters.forEach(p => form.append(p.name, p.value));
  form.append('file', new Blob([readFileSync(path)], { type: mime }), name);
  const res = await fetch(t.url, { method: 'POST', body: form });
  if (!res.ok && res.status !== 201 && res.status !== 204) throw new Error('upload ' + name + ' HTTP ' + res.status + ' ' + (await res.text()).slice(0, 300));
  const fc = check(gql(Q_CREATE, { files: [{ originalSource: t.resourceUrl, contentType: 'FILE', filename: name, duplicateResolutionMode: 'RAISE_ERROR' }] }).fileCreate, 'fileCreate');
  return fc.files[0];
}

if (process.argv[1] && process.argv[1].endsWith('upload_files.mjs')) {
  for (const p of process.argv.slice(2)) {
    const [path, as] = p.split('=');
    try { const f = await upload(path, as); console.log('OK', as || basename(path), f.id, f.fileStatus); }
    catch (e) { console.log('FAIL', path, e.message); }
  }
}
