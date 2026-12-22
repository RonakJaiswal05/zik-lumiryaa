# Puts the banner video (paper, tear, her look, the paper shreds away, she walks back) into a theme folder as the homepage's
# opening film. Safe to run twice. Used on theme/ (the live theme) and, through build_prelaunch_theme.py, on theme_prelaunch/.
#   python setup/apply_opening4.py theme
# Since 22 Dec 2026 the film is "opening5" (setup/build_opening5.py): frames 36-117 of banner_brief/video/banner_1080p.mp4,
# then the shredding tail. Served from Shopify Files as opening5.frames.lfr and opening5.m.frames.lfr (new names, so no cached
# opening4 bundle can meet the new index). Index: website_source/seq/opening5.json. The poster is still frame 0.
# The crocus and helix are inked into the video's paper, so the SVG drawing overlay goes.
# Run again after build_home.py or build_theme_assets.mjs, which regenerate these files from the prototype.
import json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'website_source'

JS_SWAPS = [
    (("{id:'opening', file:'seq/opening3.frames.webp',", "{id:'opening', file:'seq/opening4.frames.webp',"),
     "{id:'opening', file:'seq/opening5.frames.webp',"),
    (('''      // hands pull (0-1.6 s of film) briskly, the wall falls (1.6-3.8 s) slowly, she settles (3.8 s on) quicker
      var fps = (OPEN_END - PEEK) / 7.9;
      return {type:'play', f0:PEEK, f1:OPEN_END, dur:3600, warp:ramp3([0, 0.24, 0.66, 1], [PEEK, PEEK + 1.6 * fps, PEEK + 3.8 * fps, OPEN_END])};''',
      '''      // 24 fps film: she lets go (14 frames) at about real speed, the sheet falls (16 frames) a little slowed, she steps back
      return {type:'play', f0:PEEK, f1:OPEN_END, dur:3600, warp:ramp3([0, 0.2, 0.48, 1], [PEEK, PEEK + 14, PEEK + 30, OPEN_END])};'''),
     '''      // 24 fps film (opening5): she tears the paper (33 frames) at real speed, it shreds and flies out of frame (23 frames)
      // a little slowed so the pieces read, she walks back and settles (40 frames) at real speed
      return {type:'play', f0:PEEK, f1:OPEN_END, dur:4200, warp:ramp3([0, 0.33, 0.6, 1], [PEEK, PEEK + 33, PEEK + 56, OPEN_END])};'''),
    ("  var dna = $('dna'), stageEl = $('stage');",
     "  var dna = $('dna') || document.createElement('i'), stageEl = $('stage');   // the drawings are in the film now"),
    # Phones: full-HD frames (8.3 MB each decoded, up to 64 held) overran phone memory, and iPhone Safari reloaded the page
    # after a few seconds. Phones load the film at 1280 x 720 (opening4.m.frames, 3.1 MB, 3.7 MB a frame decoded), decode it
    # as it is (Safari ignores createImageBitmap's resize options), and hold at most 28 frames.
    ("scenes[0].file = 'seq/opening4.m.frames.webp'", "scenes[0].file = 'seq/opening5.m.frames.webp'"),
    ("  var SMALL = window.innerWidth < 820;\n",
     "  var SMALL = window.innerWidth < 820;\n"
     "  // phones: the opening film at 1280 x 720, decoded as it is, so a phone holds a third of the memory (setup/apply_opening4.py)\n"
     "  if (SMALL && SEQ.opening && SEQ.opening.moff) { SEQ.opening.off = SEQ.opening.moff; scenes[0].file = 'seq/opening5.m.frames.webp'; scenes[0].mob = true; }\n"),
    ("var cache = new Map(), pending = new Set(), inflight = 0, MAX = 64, INFLIGHT = 6,",
     "var cache = new Map(), pending = new Set(), inflight = 0, MAX = SMALL ? 28 : 64, INFLIGHT = SMALL ? 4 : 6,"),
    ("s.alpha ? {premultiplyAlpha:'premultiply'} : s.lab ? {} :",
     "s.alpha ? {premultiplyAlpha:'premultiply'} : (s.lab || s.mob) ? {} :"),
]


# How the film fits the screen. On screens at least 1.45:1 the text sits on the paper right of the tear, and the picture slides
# left as the tear opens to make room for it. On narrower screens the picture sits above a panel in the colour of its own bottom
# edge, and the text sits in that panel, never over her.
FIT_JS = '''  // the opening film fits the screen (setup/apply_opening4.py): on screens at least 1.45:1 the text sits on the paper right of the
  // tear and the picture slides left as the tear opens; on narrower screens the picture sits above a panel in the colour of its
  // own bottom edge, and the text sits in that panel, never over her
  var FL = {stacked:false, pf:0}, edgeMemo = new WeakMap(), ec = document.createElement('canvas'), ectx;
  ec.width = ec.height = 1; ectx = ec.getContext('2d', {willReadFrequently:true});
  function filmLayout(){
    var w = window.innerWidth, h = window.innerHeight, st = $('stage');
    FL.stacked = w / h < 1.45; FL.pf = 0;
    st.classList.toggle('stacked', FL.stacked);
    if (!FL.stacked) return;
    var need = 0;
    all('#stage .peek, #stage .thesis').forEach(function(el){ need = Math.max(need, el.offsetHeight + (parseFloat(getComputedStyle(el).bottom) || 0)); });
    FL.pf = clamp((need + 32) / h, 0.28, 0.5);
  }
  function edgeColour(img, sx, sw, ih){
    var c = edgeMemo.get(img);
    if (!c) {
      try { ectx.clearRect(0, 0, 1, 1); ectx.drawImage(img, sx, ih * 0.88, sw, ih * 0.12, 0, 0, 1, 1); var d = ectx.getImageData(0, 0, 1, 1).data; c = d[0] + ',' + d[1] + ',' + d[2]; }
      catch (e) { c = '230,217,198'; }
      edgeMemo.set(img, c);
    }
    return c;
  }
  function coverFilm(img, scale, f){
    var iw = img.videoWidth || img.width || img.naturalWidth, ih = img.videoHeight || img.height || img.naturalHeight;
    var cw = C.cv.width, ch = C.cv.height, open = ease(clamp((f - OPEN_START) / Math.max(1, PEEK - OPEN_START)));
    if (!FL.stacked) {
      var r = Math.max(cw / iw, ch / ih) * scale, w = iw * r, h = ih * r;
      C.ctx.drawImage(img, (cw - w) * (0.5 + 0.5 * open), (ch - h) * 0.42, w, h);
      return;
    }
    var bh = Math.round(ch * (1 - FL.pf)), r2 = Math.max(cw / iw, bh / ih) * scale, w2 = iw * r2, h2 = ih * r2;
    var x = clamp(cw / 2 - (0.5 - 0.09 * open) * w2, cw - w2, 0), y = (bh - h2) * 0.42;
    C.ctx.drawImage(img, x, y, w2, h2);
    var c = edgeColour(img, -x / r2, cw / r2, ih), fade = Math.round(ch * 0.1), g = C.ctx.createLinearGradient(0, bh - fade, 0, bh);
    g.addColorStop(0, 'rgba(' + c + ',0)'); g.addColorStop(1, 'rgba(' + c + ',1)');
    C.ctx.fillStyle = g; C.ctx.fillRect(0, bh - fade, cw, fade);
    C.ctx.fillStyle = 'rgb(' + c + ')'; C.ctx.fillRect(0, bh, cw, ch - bh);
  }
'''
FIT_CSS = '''
/* the opening film on screens narrower than 1.45:1 (setup/apply_opening4.py): the text sits in the panel under the picture */
.stage.stacked .peek,.stage.stacked .thesis{left:clamp(24px,6vw,104px);right:clamp(24px,6vw,104px);bottom:clamp(64px,9vh,96px);max-width:640px}
.stage.stacked .scrim{display:none}
'''


# Phones (stacked layout): the panel under the picture takes the colour of the picture's bottom edge. In opening5 paper pieces
# fly across that edge, and the panel flashed between frames, so it follows the edge colour over about a sixth of a second.
PANEL_SWAPS = [
    ("  function coverFilm(img, scale, f){\n",
     """  var PC = null, PCt = 0;
  function panelColour(c){
    var v = c.split(',').map(Number), now = performance.now(), k = PC ? Math.min(1, (now - PCt) / 160) : 1;
    PC = PC ? PC.map(function(p, i){ return p + (v[i] - p) * k; }) : v; PCt = now;
    return PC.map(Math.round).join(',');
  }
  function coverFilm(img, scale, f){\n"""),
    ("    var c = edgeColour(img, -x / r2, cw / r2, ih), fade",
     "    var c = panelColour(edgeColour(img, -x / r2, cw / r2, ih)), fade"),
]


def fit(s, where):
    if 'function coverFilm(' in s:
        return s
    s = swap(s, '  function drawScene(si, f, alpha, scale){\n', FIT_JS + '  function drawScene(si, f, alpha, scale){\n', where)
    a = s.index('  function drawScene(si, f, alpha, scale){\n')
    b = s.index('  /* ================= the film: eight states', a)
    body = s[a:b]
    head = '  function drawScene(si, f, alpha, scale){\n    var s = scenes[si], L = s.n, wrap = s.loop;\n'
    assert body.startswith(head), where
    body = head + "    var cov = si === 0 ? function(im, sc){ coverFilm(im, sc, f); } : cover;   // the opening film fits the screen\n" + body[len(head):].replace('cover(', 'cov(')
    s = s[:a] + body + s[b:]
    return swap(s, '    VH = window.innerHeight;\n', '    VH = window.innerHeight;\n    filmLayout();\n', where)


def swap(s, old, new, where):
    # old may be a tuple: the text as any earlier version of this script left it
    if new in s:
        return s
    for o in (old if isinstance(old, tuple) else (old,)):
        if s.count(o) == 1:
            return s.replace(o, new)
    raise AssertionError(f'{where}: expected one {str(old)[:90]!r}')


def apply(theme):
    theme = Path(theme)
    rd = lambda rel: (theme / rel).read_text(encoding='utf-8')
    wr = lambda rel, s: (theme / rel).write_text(s, encoding='utf-8')

    f = 'snippets/lum-seq.liquid'
    head, body = rd(f).split('\n', 1)
    seq = json.loads(body)
    seq['opening'] = json.loads((SRC / 'seq' / 'opening5.json').read_text(encoding='utf-8'))
    wr(f, head + '\n' + json.dumps(seq, separators=(',', ':')))

    f = 'assets/lumiryaa-film.js'
    s = rd(f)
    for old, new in JS_SWAPS:
        s = swap(s, old, new, f)
    s = fit(s, f)
    for old, new in PANEL_SWAPS:
        s = swap(s, old, new, f)
    wr(f, s)

    # the stylesheet and its inlined copy (build_inline_css.mjs output) both carry the fit rules
    for f in ('assets/lum-home.css', 'snippets/lum-css-home.liquid'):
        s = rd(f)
        if '.stage.stacked .peek' not in s:
            wr(f, s.rstrip('\n') + '\n' + FIT_CSS.strip('\n') + '\n')

    f = 'sections/lumiryaa-film.liquid'
    s = rd(f)
    s, n = re.subn(r'      <div class="dna" id="dna" aria-hidden="true">.*?</div>\n', '', s, flags=re.S)
    assert n <= 1, f'{f}: {n} drawing overlays'
    wr(f, s)

    f = 'layout/theme.liquid'
    wr(f, swap(rd(f), "{{ 'poster_open3.webp' | asset_url | preload_tag:", "{{ 'poster_open4.webp' | asset_url | preload_tag:", f))

    shutil.copy2(SRC / 'img' / 'poster_open4.webp', theme / 'assets' / 'poster_open4.webp')


if __name__ == '__main__':
    apply(ROOT / sys.argv[1])
    print('opening5 applied to', sys.argv[1])
