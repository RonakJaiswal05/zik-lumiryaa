// Writes setup/img_dims.json: {file: [w, h]} for every webp/png in theme/assets (for width/height attributes)
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
const dir = new URL('../theme/assets/', import.meta.url);
function dims(b){
  if (b.toString('ascii', 0, 4) === 'RIFF') {
    const t = b.toString('ascii', 12, 16);
    if (t === 'VP8 ') return [b.readUInt16LE(26) & 0x3fff, b.readUInt16LE(28) & 0x3fff];
    if (t === 'VP8L') { const n = b.readUInt32LE(21); return [(n & 0x3fff) + 1, ((n >> 14) & 0x3fff) + 1]; }
    if (t === 'VP8X') return [1 + b.readUIntLE(24, 3), 1 + b.readUIntLE(27, 3)];
  }
  if (b.readUInt32BE(0) === 0x89504e47) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  return null;
}
const out = {};
for (const f of readdirSync(dir)) if (/\.(webp|png)$/.test(f)) out[f] = dims(readFileSync(new URL(f, dir)));
writeFileSync(new URL('img_dims.json', import.meta.url), JSON.stringify(out, null, 0));
console.log(Object.keys(out).length, JSON.stringify(Object.fromEntries(Object.entries(out).filter(([k]) => /lockup|wordmark|envelope|ritual|favicon|paper/.test(k)))));
