# Builds the homepage from the approved prototype (website_source/home.src.html):
#   theme/sections/lumiryaa-film.liquid  - the <main> markup (film, lab, voices, legacy, skin, waitlist)
#   theme/assets/lumiryaa-film.js        - the film script, with paths pointed at Shopify
# Changes from the prototype are only the ones Shopify needs; each is asserted so a prototype edit can't slip by.
import io, json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / 'website_source' / 'home.src.html').read_text(encoding='utf-8')
DIMS = json.loads((ROOT / 'setup' / 'img_dims.json').read_text(encoding='utf-8'))
DIMS.update({'helix.svg': [180, 340], 'crocus.svg': [170, 300]})

def must(cond, what):
    if not cond: raise SystemExit('build_home: expected ' + what)

# ---------------- markup ----------------
m = re.search(r'<main id="top">\n(.*?)\n</main>', SRC, re.S); must(m, '<main id="top">')
html = m.group(1)

def img(mt):
    name = mt.group(1)
    attrs = '{{ \'%s\' | asset_url }}' % name
    tag = 'src="%s"' % attrs
    d = DIMS.get(name)
    return tag + (' width="%d" height="%d"' % tuple(d) if d else '')
html = re.sub(r'src="img/([^"]+)"', img, html)
# the turntable image is filled in by the script; reserve the product cut-out's shape
must('<img id="turnImg" alt="">' in html, 'turnImg'); html = html.replace('<img id="turnImg" alt="">', '<img id="turnImg" alt="" width="%d" height="%d">' % tuple(DIMS['pp_cleanser.webp']))
must('img/' not in html, 'no img/ paths left in markup')

# prices come from the products, so a price change in Shopify reaches the homepage
PRICES = {'₹1,499': '{{ pr_night }}', '₹3,649': '{{ pr_ritual }}', '₹3,896': '{{ pr_full }}', '₹599': '{{ pr_cleanser }}', '₹999': '{{ pr_serum }}', '₹799': '{{ pr_spf }}'}
for k, v in PRICES.items():
    must(k in html, 'price ' + k); html = html.replace(k, v)

# waitlist: email -> Shopify customer tagged "waitlist"; a WhatsApp number -> a prepared WhatsApp message (lumiryaa-film.js)
old_form = re.search(r'      <form class="form" id="early" novalidate>.*?      </form>', html, re.S); must(old_form, 'waitlist form')
new_form = '''      {%- form 'customer', id: 'early', class: 'form', data-wait: '' -%}
        <input type="hidden" name="contact[tags]" value="waitlist">
        <label for="contact">Email or WhatsApp number</label>
        <input id="contact" name="contact[email]" type="text" autocomplete="email" placeholder="you@example.com or +91 98…">
        <button class="btn" type="submit">Join the waitlist</button>
        <p class="msg" id="msg" role="status">{% if form.posted_successfully? %}You are on the list.{% elsif form.errors %}Please check the email address and try again.{% endif %}</p>
        <small>We write only about the launch, and you can unsubscribe at any time. <a href="/pages/privacy-policy">Privacy policy</a></small>
      {%- endform -%}'''
html = html[:old_form.start()] + new_form + html[old_form.end():]

head = '''{%- comment -%}
  The homepage: the scroll film (paper, tear, four product worlds, the ritual shelf), From leaf to lab,
  the family album, Skin up close and the waitlist. Built by setup/build_home.py from the approved prototype;
  edit the prototype and rebuild rather than editing this file by hand.
{%- endcomment -%}
{%- liquid
  assign full = 0
  for p in collections.all.products
    assign pk = p.metafields.lumiryaa.key.value
    assign pv = p.selected_or_first_available_variant
    if pk != blank and pk != 'ritual'
      assign full = full | plus: pv.price
    endif
  endfor
-%}
{%- capture pr_cleanser -%}₹499{%- endcapture -%}{%- capture pr_serum -%}₹1,299{%- endcapture -%}{%- capture pr_spf -%}₹799{%- endcapture -%}
{%- capture pr_night -%}₹1,599{%- endcapture -%}{%- capture pr_ritual -%}₹3,649{%- endcapture -%}{%- capture pr_full -%}₹4,196{%- endcapture -%}
{%- for p in collections.all.products -%}
  {%- assign pv = p.selected_or_first_available_variant -%}
  {%- case p.metafields.lumiryaa.key.value -%}
    {%- when 'cleanser' -%}{%- capture pr_cleanser -%}{% render 'lum-inr', n: pv.price, cents: true %}{%- endcapture -%}
    {%- when 'serum' -%}{%- capture pr_serum -%}{% render 'lum-inr', n: pv.price, cents: true %}{%- endcapture -%}
    {%- when 'spf' -%}{%- capture pr_spf -%}{% render 'lum-inr', n: pv.price, cents: true %}{%- endcapture -%}
    {%- when 'night' -%}{%- capture pr_night -%}{% render 'lum-inr', n: pv.price, cents: true %}{%- endcapture -%}
    {%- when 'ritual' -%}{%- capture pr_ritual -%}{% render 'lum-inr', n: pv.price, cents: true %}{%- endcapture -%}
  {%- endcase -%}
{%- endfor -%}
{%- if full > 0 -%}{%- capture pr_full -%}{% render 'lum-inr', n: full, cents: true %}{%- endcapture -%}{%- endif -%}
'''
tail = '''
<script>window.LUM_SEQ = {% render 'lum-seq' %};</script>
<script src="{{ 'lumiryaa-film.js' | asset_url }}" defer></script>

{% schema %}
{
  "name": "Homepage film",
  "class": "lum-film",
  "settings": [
    { "type": "paragraph", "content": "The scroll film and the sections under it are the approved design. Product names, prices and links come from the products; frame bundles and films come from Files." }
  ],
  "presets": [{ "name": "Homepage film" }]
}
{% endschema %}
'''
(ROOT / 'theme' / 'sections' / 'lumiryaa-film.liquid').write_text(head + html + '\n' + tail, encoding='utf-8', newline='\n')

# ---------------- script ----------------
s = re.search(r'<script>\n\(function\(\)\{\n  var SEQ = /\*__SEQ__\*/null;\n(.*?)\n\}\)\(\);\n</script>\n</body>', SRC, re.S); must(s, 'film script')
js = s.group(1)

def rep(old, new, count=1):
    global js
    n = js.count(old); must(n == count, '%d x %r (found %d)' % (count, old[:60], n))
    js = js.replace(old, new)

# phones get the _m films and lab bundles under 820 px (the brief), the prototype switched at 760
rep('window.innerWidth < 760', 'window.innerWidth < 820', 2)
# every prototype path (img/, vid/, seq/) goes through U(): theme assets, or Shopify Files for bundles and films
rep("    var d = SEQ[s.id];\n    s.n = d.n;", "    var d = SEQ[s.id];\n    s.file = U(s.file); s.poster = U(s.poster); s.vsrc = U(s.vsrc);\n    s.n = d.n;")
rep("  var TURN_IMG = {3:'img/pp_cleanser.webp', 4:'img/pp_serum.webp', 5:'img/pp_sunscreen.webp', 6:'img/pp_night_b.webp'};",
    "  var TURN_IMG = {3:U('img/pp_cleanser.webp'), 4:U('img/pp_serum.webp'), 5:U('img/pp_sunscreen.webp'), 6:U('img/pp_night_b.webp')};")
# lazy-load: the From leaf to lab bundles wait until the visitor is on the way there
rep("  function load(i){\n    if (i >= ORDER.length) { loadEl.style.opacity = '0'; return; }\n    var s = scenes[ORDER[i]];\n",
    "  function load(i){\n    if (i >= ORDER.length) { loadEl.style.opacity = '0'; return; }\n    var s = scenes[ORDER[i]];\n    if (s.lab && !labGate.open) { labGate.wait = i; loadEl.style.opacity = '0'; return; }\n")
rep("  load(0);\n", "  // the film's own bundle starts once the page has loaded, so it never competes with the first paint\n  if (document.readyState === 'complete') load(0); else window.addEventListener('load', function(){ load(0); }, {once:true});\n")
rep("  function markSteps(st){ ", "  function markSteps(st){ if (st >= 5) openLabs(); ")
# product links go to the Shopify product pages
rep("location.href = 'product.html?p=' + ({cleanser:'cleanser',serum:'serum',sunscreen:'spf',night:'night'}[PROD_PZ[st]] || 'serum');",
    "location.href = productUrl({cleanser:'cleanser',serum:'serum',sunscreen:'spf',night:'night'}[PROD_PZ[st]] || 'serum');")
rep("e.preventDefault(); location.href = 'product.html?p=' + (STORE[t.getAttribute('data-open')] || 'serum');",
    "e.preventDefault(); location.href = productUrl(STORE[t.getAttribute('data-open')] || 'serum');")
# waitlist: Shopify customer form for email; WhatsApp numbers open a prepared message to the care number
old_wait = js[js.index("  $('early').addEventListener('submit', function(e){"):]
must(old_wait.rstrip().endswith('});'), 'waitlist handler at the end')
js = js[:js.index("  $('early').addEventListener('submit', function(e){")] + '''  $('early').addEventListener('submit', function(e){
    e.preventDefault();
    var form = this, input = $('contact'), val = input.value.trim(), msg = $('msg'), btn = form.querySelector('button[type=submit]');
    if (!val) { msg.textContent = 'Enter an email address or a WhatsApp number.'; input.focus(); return; }
    var digits = val.replace(/[^0-9]/g, '');
    if (val.indexOf('@') < 0 && digits.length >= 10 && /^[+0-9 ()-]+$/.test(val)) {
      var tel = (LUM.CONFIG.care.tel || '').replace(/[^0-9]/g, '');
      msg.textContent = 'Opening WhatsApp: send the message to join the list.';
      window.open('https://wa.me/' + tel + '?text=' + encodeURIComponent('Please add me to the Lumiryaa waitlist. My WhatsApp number is ' + val + '.'), '_blank', 'noopener');
      return;
    }
    if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(val)) { msg.textContent = 'Please check the email address, or enter a WhatsApp number.'; input.focus(); return; }
    btn.disabled = true; msg.textContent = 'Adding you…';
    LUM.sendForm(form).then(function(res){
      if (res === 'challenge') return;
      if (res === 'ok') { msg.textContent = 'You are on the list.'; $('env').classList.add('open'); form.reset(); }
      else msg.textContent = 'Please check the email address and try again.';
    }).catch(function(){ msg.textContent = 'Something went wrong. Please try again.'; }).then(function(){ btn.disabled = false; });
  });
  if (/[?&]customer_posted=true/.test(location.search)) $('env').classList.add('open');'''

prelude = '''  var SEQ = window.LUM_SEQ, LA = LUM.A, LF = LUM.F;
  // prototype paths -> Shopify: img/ = theme assets, vid/ = films in Files, seq/*.webp = frame bundles in Files (.lfr, byte-exact)
  function U(p){
    if (!p) return p;
    if (p.indexOf('img/') === 0) return LA + p.slice(4);
    if (p.indexOf('vid/') === 0) return LF + p.slice(4);
    if (p.indexOf('seq/') === 0) return LF + p.slice(4).replace(/\\.webp$/, '.lfr');
    return p;
  }
  function productUrl(k){ var it = k === 'ritual' ? LUM.RITUAL : LUM.PRODUCTS[k]; return (it && it.url) || LUM.R.shop; }
  // From leaf to lab bundles are large: fetch them once the visitor reaches the products, scrolls, or the lab comes into view
  var labGate = {open:false, wait:-1};
  function openLabs(){ if (labGate.open) return; labGate.open = true; if (labGate.wait >= 0) { var w = labGate.wait; labGate.wait = -1; load(w); } }
  window.addEventListener('scroll', function onS(){ if (window.scrollY > window.innerHeight * 0.3) { window.removeEventListener('scroll', onS); openLabs(); } }, {passive:true});
  (function(){ var el = document.getElementById('ingredients'); if (!el || !('IntersectionObserver' in window)) return; var io = new IntersectionObserver(function(es){ if (es[0].isIntersecting) { io.disconnect(); openLabs(); } }); io.observe(el); })();
'''
out = '''/* LUMIRYAA homepage film: paper, tear, four product worlds, the ritual shelf, From leaf to lab, the family album,
   Skin up close and the waitlist. Ported from the approved prototype (home.src.html) by setup/build_home.py;
   rebuild rather than editing by hand. Runs once assets/lum-site.js has booted (cart, drawers, forms). */
(function(){
function film(){
''' + prelude + js + '''
}
var L = window.LUM = window.LUM || {};
if (L.addFlow) film(); else (L.ready = L.ready || []).push(film);
})();
'''
(ROOT / 'theme' / 'assets' / 'lumiryaa-film.js').write_text(out, encoding='utf-8', newline='\n')
print('built lumiryaa-film.liquid (%d bytes) and lumiryaa-film.js (%d bytes)' % (len(head + html + tail), len(out)))
