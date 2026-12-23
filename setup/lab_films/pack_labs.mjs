// Finished leaf-to-lab frames -> the site's format, in out/site (nothing on the site or in website_source is touched).
//   node pack_labs.mjs            every pair that has all 78 frames in out/final/<pair>
// Per pair: lab<n>.hd.webp (1600 px) and lab<n>.m.webp (1100 px), the frames one after another in the player's
// loading order, lab<n>_poster.webp (the first frame), lab<n>_preview.mp4 to look at, and one labs.json with the
// offsets lumiryaa-film.js reads. The order is the one the site already uses: last frame, first frame, then ever
// finer steps, so the scroll works while the file is still loading.
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), src = process.env.LAB_SRC || path.join(here, 'out', 'final'), out = process.env.LAB_OUT || path.join(here, 'out', 'site');
const live = JSON.parse(fs.readFileSync(path.join(here, '..', '..', 'website_source', 'seq', 'labs.json'), 'utf8'));
const N = 78, SIZES = [['hd', 1600, 88], ['m', 1100, 84]];
fs.mkdirSync(out, { recursive: true });
const ff = (...a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a]);
const jf = path.join(out, 'labs.json'), json = fs.existsSync(jf) ? JSON.parse(fs.readFileSync(jf, 'utf8')) : {};
for (const pair of ['lab1_neem', 'lab2_kumkumadi', 'lab3_hibiscus', 'lab4_saffron']) {
  const id = pair.slice(0, 4), dir = path.join(src, pair);
  const frames = fs.existsSync(dir) ? fs.readdirSync(dir).filter(f => /^f_\d{4}\.png$/.test(f)) : [];
  if (frames.length < N) { console.log(pair, 'has', frames.length, 'of', N, 'frames: skipped'); continue; }
  const o = { n: N, order: live[id].order, poster: live[id].poster, hd: 1 };
  if (o.order.length !== N || new Set(o.order).size !== N) throw new Error('order of ' + id);
  for (const [tag, w, q] of SIZES) {
    const tmp = path.join(out, `_${id}_${tag}`); fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp);
    ff('-start_number', '0', '-i', path.join(dir, 'f_%04d.png'), '-vf', `scale=${w}:-2:flags=lanczos`, '-c:v', 'libwebp', '-quality', String(q), '-compression_level', '6', '-start_number', '0', path.join(tmp, 'f_%04d.webp'));
    const off = [0], parts = o.order.map(k => { const b = fs.readFileSync(path.join(tmp, `f_${String(k).padStart(4, '0')}.webp`)); off.push(off[off.length - 1] + b.length); return b; });
    fs.writeFileSync(path.join(out, `${id}.${tag}.webp`), Buffer.concat(parts)); o[tag === 'hd' ? 'off' : 'moff'] = off;
    if (tag === 'hd') fs.copyFileSync(path.join(tmp, 'f_0000.webp'), path.join(out, `${id}_poster.webp`));
    fs.rmSync(tmp, { recursive: true });
    console.log(id, tag, (off[N] / 1e6).toFixed(1) + ' MB');
  }
  // the preview plays as on the site: the first frame, 3 s of change with an ease in and out, the last frame
  ff('-start_number', '0', '-framerate', '26', '-i', path.join(dir, 'f_%04d.png'), '-vf', 'tpad=start_mode=clone:start_duration=1:stop_mode=clone:stop_duration=1.5,scale=1920:-2:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-movflags', '+faststart', path.join(out, `${id}_preview.mp4`));
  json[id] = o; fs.writeFileSync(jf, JSON.stringify(json));
}
