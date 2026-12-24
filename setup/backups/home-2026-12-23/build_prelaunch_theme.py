# Builds theme_prelaunch/ (the site from 1 January) from theme/ (the live Lumiryaa theme).
# Phases, from Theme settings > Launch (automatic by default):
#   brand  1 Jan 00:00 to 8 Jan noon   the site is open; no product is shown, only its step, Ayurvedic ingredient and benefits
#   night  8 Jan noon to 15 Jan noon   Repair & Reset is revealed everywhere: shelf, its world in the film, lab, shop, its page
#   full   from 15 Jan noon            the live theme as it is
# The film skips the worlds of products not yet revealed, and never loads their films or frames.
# Run from the project root: python setup/build_prelaunch_theme.py
import json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, OVER = ROOT / 'theme', ROOT / 'theme_prelaunch', ROOT / 'setup' / 'prelaunch_themes' / 'prelaunch'

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
for f in OVER.rglob('*'):
    if f.is_file():
        dst = OUT / f.relative_to(OVER)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)


def rd(rel):
    return (OUT / rel).read_text(encoding='utf-8')


def wr(rel, s):
    (OUT / rel).write_text(s, encoding='utf-8')


def sub(s, old, new, n=1, where=''):
    c = s.count(old)
    assert c == n, f'{where}: expected {n} of {old[:70]!r}, found {c}'
    return s.replace(old, new)


def rsub(s, pat, fn, n, where=''):
    out, c = re.subn(pat, fn, s, flags=re.S)
    assert c == n, f'{where}: expected {n} matches of {pat[:60]!r}, found {c}'
    return out


HEAD = '''{%- capture pl_raw -%}{% render 'lum-phase' %}{%- endcapture -%}
{%- liquid
  assign pl_parts = pl_raw | strip | split: '|'
  assign pl_phase = pl_parts[0]
  assign pl_night = pl_parts[1] | plus: 0
  assign pl_full = pl_parts[2] | plus: 0
  case pl_phase
    when 'full'
      assign pl_lit = 'cleanser,serum,spf,night,ritual' | split: ','
    when 'night'
      assign pl_lit = 'night' | split: ','
    else
      assign pl_lit = 'none' | split: ','
  endcase
-%}
'''
SKIP = '{%- unless pl_phase == \'full\' or pl_lit contains p.metafields.lumiryaa.key.value -%}{%- continue -%}{%- endunless -%}'
SOON = "{%- unless pl_phase == 'full' -%}{% render 'lum-soon', pl_lit: pl_lit, pl_phase: pl_phase, pl_night: pl_night, pl_full: pl_full %}{%- endunless -%}"


def head(s):
    return HEAD + s


def skip_tag(s, loop, n, where):
    return sub(s, loop, loop + SKIP, n, where)


def skip_liquid(s, loop_line, indent, n, where):
    i = ' ' * indent
    add = f"\n{i}unless pl_phase == 'full' or pl_lit contains p.metafields.lumiryaa.key.value\n{i}  continue\n{i}endunless"
    return sub(s, loop_line, loop_line + add, n, where)


# ---------- settings: Launch ----------
schema = json.loads(rd('config/settings_schema.json'))
schema.append({
    "name": "Launch",
    "settings": [
        {"type": "paragraph", "content": "Each product appears on the site at its reveal time. Until then the shelf, the shop and its page show its step, its Ayurvedic ingredient and its benefits: never its name, its clinical active or its doses."},
        {"type": "select", "id": "pl_phase", "label": "What the site shows", "default": "auto", "options": [
            {"value": "auto", "label": "Follow the reveal times"},
            {"value": "brand", "label": "Before the first reveal"},
            {"value": "night", "label": "Night cream revealed"},
            {"value": "full", "label": "Every product"}]},
        {"type": "text", "id": "pl_night_at", "label": "Night cream revealed at", "default": "2027-01-08T12:00:00+05:30", "info": "India time, written as 2027-01-08T12:00:00+05:30"},
        {"type": "text", "id": "pl_full_at", "label": "Every product revealed at", "default": "2027-01-15T12:00:00+05:30", "info": "India time, written as 2027-01-15T12:00:00+05:30"}
    ]
})
wr('config/settings_schema.json', json.dumps(schema, indent=2, ensure_ascii=False) + '\n')

# previews of each phase on the unpublished theme: /?view=brand, /?view=night, /?view=full
idx = rd('templates/index.json')
for v in ('brand', 'night', 'full'):
    wr(f'templates/index.{v}.json', idx)

# ---------- layout ----------
f = 'layout/theme.liquid'
s = rd(f)
s = sub(s, '''      assign page_kind = template.name | append: '.' | append: template.suffix
    endif
  -%}''', '''      assign page_kind = template.name | append: '.' | append: template.suffix
    endif
  -%}
''' + HEAD.replace('{%- liquid', '{%- liquid', 1) + '''  {%- liquid
    assign pl_sealed = false
    if pl_phase != 'full'
      if template.name == 'product'
        unless pl_lit contains product.metafields.lumiryaa.key.value
          assign pl_sealed = true
        endunless
      elsif template.name == 'article' or template.name == 'blog'
        assign pl_sealed = true
      endif
    endif
    assign pl_next = 0
    if pl_phase == 'brand'
      assign pl_next = pl_night
    elsif pl_phase == 'night'
      assign pl_next = pl_full
    endif
    assign pl_now = 'now' | date: '%s' | plus: 0
    assign pl_until = pl_full | plus: 1209600
  -%}''', 1, f)
s = sub(s, "    {%- if template.name == 'index' -%}{{ shop.name }} | {{ settings.home_title",
        "    {%- if pl_sealed -%}{% if template.name == 'product' %}Coming soon{% else %}Journal{% endif %} | {{ shop.name }}\n    {%- elsif template.name == 'index' -%}{{ shop.name }} | {{ settings.home_title", 1, f)
s = sub(s, "    assign meta_desc = meta_desc | default: settings.brand_description | strip_html | strip_newlines | strip\n",
        "    assign meta_desc = meta_desc | default: settings.brand_description | strip_html | strip_newlines | strip\n    if pl_sealed\n      assign meta_desc = settings.brand_description | strip_html | strip_newlines | strip\n    endif\n", 1, f)
s = sub(s, "  {% render 'lum-meta', meta_desc: meta_desc %}",
        "  {%- if pl_sealed -%}<meta name=\"robots\" content=\"noindex\">{%- else -%}{% render 'lum-meta', meta_desc: meta_desc, pl_phase: pl_phase, pl_lit: pl_lit %}{%- endif -%}", 1, f)
s = sub(s, "  {%- endif -%}\n  </style>", "  {%- endif -%}\n  {% render 'lum-css-prelaunch' %}\n  </style>", 1, f)
s = sub(s, "  {% render 'lum-data' %}",
        "  <script>window.LUM_PL = { phase: {{ pl_phase | json }}, lit: {{ pl_lit | json }}, next: {{ pl_next }}, night: {{ pl_night }}, full: {{ pl_full }}, fresh: {% if pl_now < pl_until %}true{% else %}false{% endif %} };</script>\n  {% render 'lum-data', pl_phase: pl_phase, pl_lit: pl_lit %}", 1, f)
s = sub(s, "  <script src=\"{{ 'lum-site.js' | asset_url }}\" defer></script>",
        '''  {%- unless pl_phase == 'full' -%}
    {%- assign pl_keys = 'cleanser,serum,spf,night,ritual' | split: ',' -%}
    {%- for k in pl_keys -%}
      {%- unless pl_lit contains k -%}
        {%- if k == 'night' -%}{%- assign pl_at = pl_night -%}{%- else -%}{%- assign pl_at = pl_full -%}{%- endif -%}
        {%- assign pl_day = pl_at | date: '%A %-d %B, %-l %P' -%}
        <template id="pl-card-{{ k }}">{% render 'lum-step', k: k, day: pl_day %}<a class="pl-btn" href="{{ routes.root_url }}#waitlist" style="margin-top:20px">Tell me first</a></template>
      {%- endunless -%}
    {%- endfor -%}
  {%- endunless -%}
  <script src="{{ 'lum-site.js' | asset_url }}" defer></script>
  <script src="{{ 'lum-prelaunch.js' | asset_url }}" defer></script>''', 1, f)
wr(f, s)

# ---------- product data for the site script ----------
f = 'snippets/lum-data.liquid'
s = rd(f)
s = sub(s, "  {%- if k == blank -%}{%- continue -%}{%- endif -%}",
        "  {%- if k == blank -%}{%- continue -%}{%- endif -%}\n  {%- unless pl_phase == 'full' or pl_lit contains k -%}{%- continue -%}{%- endunless -%}", 1, f)
s = sub(s, '{%- enddoc -%}', '''  @param {string} [pl_phase] - the launch phase: brand, night or full
  @param {object} [pl_lit] - the product keys already revealed
{%- enddoc -%}''', 1, f) if '{%- enddoc -%}' in s else s
wr(f, s)

# ---------- structured data ----------
f = 'snippets/lum-meta.liquid'
s = rd(f)
s = sub(s, '"knowsAbout": ["Ayurvedic skincare", "Niacinamide", "Retinol", "Kumkumadi", "Cica", "Sunscreen", "Skincare routine"],',
        '"knowsAbout": [{% if pl_phase == \'full\' %}"Ayurvedic skincare", "Niacinamide", "Retinol", "Kumkumadi", "Cica", "Sunscreen", "Skincare routine"{% else %}"Ayurvedic skincare", "Skincare routine"{% endif %}],', 1, f)
s = sub(s, '{%- for p in collection.products -%}{ "@type": "ListItem", "position": {{ forloop.index }}, "url": {{ request.origin | append: p.url | json }}, "name": {{ p.title | json }} }{% unless forloop.last %},{% endunless %}{%- endfor -%}',
        '{%- assign pl_first = true -%}{%- for p in collection.products -%}' + SKIP + '{% unless pl_first %},{% endunless %}{%- assign pl_first = false -%}{ "@type": "ListItem", "position": {{ forloop.index }}, "url": {{ request.origin | append: p.url | json }}, "name": {{ p.title | json }} }{%- endfor -%}', 1, f)
s = sub(s, '{%- for i in (1..4) -%}{%- for p in collections.all.products -%}{%- if p.metafields.lumiryaa.step.value == i -%}{%- for q in p.metafields.lumiryaa.faq.value -%}',
        '{%- for i in (1..4) -%}{%- for p in collections.all.products -%}' + SKIP + '{%- if p.metafields.lumiryaa.step.value == i -%}{%- for q in p.metafields.lumiryaa.faq.value -%}', 1, f)
if '{%- enddoc -%}' in s:
    s = sub(s, '{%- enddoc -%}', '''  @param {string} [pl_phase] - the launch phase: brand, night or full
  @param {object} [pl_lit] - the product keys already revealed
{%- enddoc -%}''', 1, f)
wr(f, s)

# ---------- footer ----------
f = 'sections/footer.liquid'
s = head(rd(f))
for k, label in (('cleanser', 'Velvet Melt Cleanser'), ('serum', 'Velvet Radiance Serum'), ('spf', 'Radiance Veil'), ('night', 'Repair &amp; Reset')):
    li = '      <li><a href="{{ u_%s }}">%s</a></li>\n' % (k, label)
    s = sub(s, li, "      {%- if pl_lit contains '" + k + "' %}\n" + li + "      {%- endif %}\n", 1, f)
s = sub(s, '      <li><a href="{{ u_ritual }}">The full ritual</a></li>', "      {%- if pl_phase == 'full' %}<li><a href=\"{{ u_ritual }}\">The full ritual</a></li>{% endif -%}", 1, f)
s = skip_tag(s, '        {%- for p in by_step -%}', 1, f)
s = sub(s, '      <a href="{{ u_ritual }}">The Ritual</a>', "      {%- if pl_phase == 'full' %}<a href=\"{{ u_ritual }}\">The Ritual</a>{% endif -%}", 1, f)
wr(f, s)

# ---------- shop ----------
f = 'sections/main-collection.liquid'
s = head(rd(f))
s = skip_tag(s, '{%- for p in collection.products -%}', 3, f)
s = sub(s, "    assign intro = section.settings.intro\n", "    assign intro = section.settings.intro\n    unless pl_phase == 'full'\n      assign intro = 'Four steps, each pairing one Ayurvedic ingredient with one clinical active, at doses printed on the pack. Each step goes on sale the moment it is revealed.'\n    endunless\n", 1, f)
s = sub(s, '<div class="filt">', "<div class=\"filt\"{% unless pl_phase == 'full' %} hidden{% endunless %}>", 1, f)
s = sub(s, '<div class="shop-grid" data-grid>{{ grid }}</div>', '<div class="shop-grid" data-grid>{{ grid }}</div>\n    ' + SOON, 1, f)
wr(f, s)

f = 'sections/collection-compare.liquid'
s = head(rd(f))
s = skip_liquid(s, '    for p in collections.all.products', 4, 1, f)
s = sub(s, '<div class="wrap">\n  <section class="cmp"', "{%- if pl_phase == 'full' -%}\n<div class=\"wrap\">\n  <section class=\"cmp\"", 1, f)
s = sub(s, '{% schema %}', '{%- endif -%}\n{% schema %}', 1, f)
wr(f, s)

# ---------- product page ----------
f = 'sections/main-product.liquid'
s = head(rd(f))
s = sub(s, "  assign ritual = all_products['the-ritual']\n", "  assign ritual = all_products['the-ritual']\n  unless pl_phase == 'full'\n    assign ritual = nil\n  endunless\n", 1, f)
s = skip_liquid(s, '    for p in collections.all.products', 4, 1, f)
s = sub(s, "-%}\n{%- capture icon_minus -%}", '''-%}
{%- liquid
  assign pl_k = product.metafields.lumiryaa.key.value | default: 'ritual'
  if template.suffix == 'ritual'
    assign pl_k = 'ritual'
  endif
  assign pl_sealed = false
  unless pl_phase == 'full' or pl_lit contains pl_k
    assign pl_sealed = true
  endunless
-%}
{%- if pl_sealed -%}
  {% render 'lum-sealed', k: pl_k, pl_night: pl_night, pl_full: pl_full %}
{%- else -%}
{%- capture icon_minus -%}''', 1, f)
s = sub(s, "      {%- endfor -%}\n    </div></div></section>\n\n  {%- unless is_set -%}", "      {%- endfor -%}\n    </div></div></section>\n  " + SOON + "\n\n  {%- unless is_set -%}", 1, f)
s = sub(s, '{% schema %}', '{%- endif -%}\n{% schema %}', 1, f)
wr(f, s)

# ---------- search, 404, help, ingredients, founders ----------
f = 'sections/main-search.liquid'
s = head(rd(f))
s = skip_tag(s, '{%- for p in prods -%}', 1, f)
s = skip_tag(s, '        {%- for p in collections.all.products -%}', 1, f)
s = sub(s, "        assign others = search.results | where: 'object_type', 'article'\n",
        "        assign others = search.results | where: 'object_type', 'article'\n        unless pl_phase == 'full'\n          assign others = '' | split: ','\n        endunless\n", 1, f)
s = sub(s, 'placeholder="Try neem, retinol or SPF"', "placeholder=\"{% if pl_phase == 'full' %}Try neem, retinol or SPF{% else %}Try neem, saffron or kumkumadi{% endif %}\"", 1, f)
s = sub(s, 'Try neem, retinol or SPF.', "{% if pl_phase == 'full' %}Try neem, retinol or SPF.{% else %}Try neem, saffron or kumkumadi.{% endif %}", 1, f)
s = sub(s, "      {%- endfor -%}\n    </div>\n  {%- endif -%}\n", "      {%- endfor -%}\n    </div>\n  {%- endif -%}\n  " + SOON + "\n", 1, f)
wr(f, s)

f = 'sections/main-404.liquid'
s = head(rd(f))
s = skip_tag(s, '{%- for p in collections.all.products -%}', 1, f)
wr(f, s)

f = 'sections/page-help.liquid'
s = head(rd(f))
s = sub(s, "body: 'Cleanse with Velvet Melt, treat with Velvet Radiance, protect with Radiance Veil in the morning, and repair with Repair & Reset at night.'", 'body: pl_order', 1, f)
s = sub(s, HEAD, HEAD + '''{%- liquid
  assign pl_order = 'Cleanse with Velvet Melt, treat with Velvet Radiance, protect with Radiance Veil in the morning, and repair with Repair & Reset at night.'
  unless pl_phase == 'full'
    assign pl_nd = pl_night | date: '%-d %B'
    assign pl_fd = pl_full | date: '%-d %B'
    assign pl_order = 'Cleanse, then treat, then protect in the morning, and repair at night. The repair step is revealed on ' | append: pl_nd | append: ', the other three on ' | append: pl_fd | append: '.'
  endunless
-%}
''', 1, f)
s = skip_tag(s, '          {%- for p in collections.all.products -%}', 1, f)
wr(f, s)

f = 'sections/page-ingredients.liquid'
s = head(rd(f))
s = skip_tag(s, '      {%- for p in collections.all.products -%}', 1, f)
s = sub(s, '  </div>\n  <div style="height:72px"></div>\n</div>', '  </div>\n  ' + SOON + '\n  <div style="height:72px"></div>\n</div>', 1, f)
wr(f, s)

f = 'sections/page-founders.liquid'
s = head(rd(f))
s = sub(s, '<p>One clinical active alongside it: Niacinamide, Cica Exosomes, Retinol, at a dose a dermatologist stands behind.</p>',
        "<p>One clinical active alongside it{% if pl_phase == 'full' %}: Niacinamide, Cica Exosomes, Retinol,{% endif %} at a dose a dermatologist stands behind.</p>", 1, f)
wr(f, s)

# ---------- the Journal names every product: closed until the full ritual ----------
for f in ('sections/main-blog.liquid', 'sections/main-article.liquid'):
    s = rd(f)
    i = s.index('{% schema %}')
    s = HEAD + "{%- if pl_phase == 'full' -%}\n" + s[:i] + "{%- else -%}\n  {% render 'lum-sealed-journal', pl_full: pl_full %}\n{%- endif -%}\n" + s[i:]
    wr(f, s)

# ---------- answers for AI assistants: the brand only, until the full ritual ----------
BRAND_LLMS = '''# Lumiryaa

> Lumiryaa is an Indian skincare brand from Kota, Rajasthan: a four-step ritual (cleanse, treat, protect, repair) in which every product pairs one Ayurvedic ingredient with one clinical active, with both doses printed on the front of the pack. The products are revealed one at a time in January 2027; their details appear on the site as each is revealed.

- Company: TASV Cosmeceuticals Pvt. Ltd., 629-B, 1st Floor, Shastri Nagar, Dadabari, Kota, Rajasthan 324009.
- [Our story]({{ request.origin }}/pages/our-story)
- [Founders]({{ request.origin }}/pages/founders)
'''
for f in ('templates/llms.txt.liquid', 'templates/llms-full.txt.liquid'):
    p = OUT / f
    if not p.exists():
        continue
    s = p.read_text(encoding='utf-8')
    m = re.match(r'(\{%-? comment -?%\}.*?\{%-? endcomment -?%\}\n?)', s, re.S)
    pre = m.group(1) if m else ''
    body = s[len(pre):]
    lay = ''
    if body.startswith('{%- layout none -%}'):
        lay, body = '{%- layout none -%}\n', body[len('{%- layout none -%}'):].lstrip('\n')
    s = pre + lay + "{%- comment -%} Every product is revealed at 15 January 2027, 12 pm India time (1799994600); keep in step with Theme settings > Launch. {%- endcomment -%}\n{%- assign pl_now = 'now' | date: '%s' | plus: 0 -%}\n{%- if pl_now >= 1799994600 -%}\n" + body + "{%- else -%}\n" + BRAND_LLMS + "{%- endif -%}\n"
    wr(f, s)

# ---------- the homepage ----------
f = 'sections/lumiryaa-film.liquid'
s = head(rd(f))
s = sub(s, HEAD, HEAD + '''{%- liquid
  assign pl_nday = pl_night | date: '%A %-d %B, %-l %P'
  assign pl_fday = pl_full | date: '%A %-d %B, %-l %P'
  assign pl_nshort = pl_night | date: '%-d %b'
  assign pl_fshort = pl_full | date: '%-d %b'
-%}
''', 1, f)
s = sub(s, '<button class="btn" type="button" data-go="7">Shop the ritual</button>',
        "<button class=\"btn\" type=\"button\" data-go=\"7\">{% if pl_phase == 'full' %}Shop the ritual{% else %}See the ritual shelf{% endif %}</button>", 1, f)
s = sub(s, '<p>Care became Lumiryaa. Keep scrolling to meet the four.</p>',
        "<p>{% case pl_phase %}{% when 'full' %}Care became Lumiryaa. Keep scrolling to meet the four.{% when 'night' %}Care became Lumiryaa. Keep scrolling to meet the first of the four.{% else %}Care became Lumiryaa. Keep scrolling to the ritual shelf.{% endcase %}</p>", 1, f)

STATE_KEY = {'3': 'cleanser', '4': 'serum', '5': 'spf', '6': 'night'}


def prod_block(m):
    k = STATE_KEY[m.group(1)]
    return ("{%- if pl_lit contains '" + k + "' -%}\n" + m.group(0) + "{%- else -%}\n      <div class=\"prod ov\" data-s=\"" + m.group(1) + "\" hidden><span class=\"drag-hint\"></span></div>\n{%- endif -%}\n")


s = rsub(s, r'      <div class="prod ov" data-s="([3-6])".*?<span class="drag-hint">.*?</span>\n      </div>\n', prod_block, 4, f)

for st, k in STATE_KEY.items():
    s = rsub(s, r'        <button type="button" data-go="' + st + r'"><span>[^<]*</span><i></i></button>\n',
             lambda m, st=st, k=k: "        {%- if pl_lit contains '" + k + "' %}\n" + m.group(0) + "        {%- else %}\n        <button type=\"button\" data-go=\"" + st + "\" hidden tabindex=\"-1\"><span></span><i></i></button>\n        {%- endif %}\n", 1, f)

SIL = {'cleanser': ('481', '1147'), 'serum': ('479', '1146'), 'spf': ('471', '1092'), 'night': ('626', '572')}
VERB = {'cleanser': ('Cleanse', 1), 'serum': ('Treat', 2), 'spf': ('Protect', 3), 'night': ('Repair', 4)}


def shelf_item(m):
    k, style, rest = m.group(1), m.group(2), m.group(3)
    w, h = SIL[k]
    sil = "{{ 'pl_sil_%s.webp' | asset_url }}" % k
    lit = m.group(0).replace('<button class="sp" type="button" data-open="%s"' % k, '<button class="sp" type="button" data-open="%s" data-k="%s"' % (k, k), 1)
    lit = lit.replace('"><img src=', '"><i class="pl-halo" aria-hidden="true"></i><img class="pl-silb" src="%s" width="%s" height="%s" alt=""><img src=' % (sil, w, h), 1)
    lit = lit.replace('<span class="sp-lab">', '<i class="pl-beam" aria-hidden="true"></i><span class="sp-lab">', 1)
    date = '{{ pl_nshort }}' if k == 'night' else '{{ pl_fshort }}'
    day = '{{ pl_nday }}' if k == 'night' else '{{ pl_fday }}'
    verb, n = VERB[k]
    dark = ('<button class="sp pl-dark" type="button" data-step="%s" data-k="%s" style="%s" aria-label="Step %d, %s: revealed %s"><img src="%s" width="%s" height="%s" alt=""><span class="sp-lab"><b>%s</b><span>%s</span></span></button>'
            % (k, k, style, n, verb.lower(), day, sil, w, h, verb, date))
    return "{%- if pl_lit contains '" + k + "' -%}\n" + lit + "\n          {%- else -%}\n          " + dark + "\n          {%- endif -%}"


s = rsub(s, r'<button class="sp" type="button" data-open="(\w+)" style="([^"]*)" aria-label="[^"]*">(.*?)</button>', shelf_item, 4, f)

s = sub(s, '<div class="shelf-head"><h2>The ritual</h2><p>Four steps, used in this order. Select a product to see what is inside.</p></div>',
        "<div class=\"shelf-head\"><h2>The ritual</h2><p>{% case pl_phase %}{% when 'full' %}Four steps, used in this order. Select a product to see what is inside.{% when 'night' %}Repair is here. Cleanse, treat and protect arrive {{ pl_fday }}.{% else %}Four steps, revealed in turn. The first arrives {{ pl_nday }}. Select a step to see what is in it.{% endcase %}</p></div>", 1, f)

foot = re.search(r'        <div class="shelf-foot">.*?\n        </div>\n', s, re.S).group(0)
s = sub(s, foot, "{%- if pl_phase == 'full' -%}\n" + foot + '''{%- elsif pl_phase == 'night' -%}
        <div class="shelf-foot">
          <div class="t"><b>The other three arrive</b><span>{{ pl_fday }}</span></div>
          {% render 'lum-count', at: pl_full, label: 'Time until cleanse, treat and protect are revealed' %}
          <div class="r"><div class="amt"><b>{{ pr_night }}</b><s></s></div><button class="btn brass add" type="button" data-add="night">Add Repair &amp; Reset</button></div>
        </div>
{%- else -%}
        <div class="shelf-foot">
          <div class="t"><b>The first step arrives</b><span>{{ pl_nday }}</span></div>
          {% render 'lum-count', at: pl_night, label: 'Time until the first product is revealed' %}
          <div class="r"><a class="btn brass" href="#waitlist">Tell me first</a></div>
        </div>
{%- endif -%}
''', 1, f)

LAB = {'0': ('cleanser', 'Neem', 1), '1': ('serum', 'Kumkumadi', 2), '2': ('spf', 'Hibiscus', 3), '3': ('night', 'Saffron', 4)}


def lab_pair(m):
    k, herb, n = LAB[m.group(1)]
    w, h = SIL[k]
    date = '{{ pl_nshort }}' if k == 'night' else '{{ pl_fshort }}'
    wide = ' wide' if k == 'night' else ''
    dark = ('      <div class="lpair" data-k="%s">\n        <div class="lsrc"><span>Ayurveda</span><b>%s</b></div>\n'
            '        <div class="ldst"><span>Clinical</span><b><span class="pl-vh">Revealed %s</span><span aria-hidden="true"><span class="pl-rd" style="--n:2"></span> <span class="pl-rd" style="--n:9"></span></span></b></div>\n'
            '        <button class="lprod" type="button" data-step="%s"><img class="pl-silimg%s" src="{{ \'pl_sil_%s.webp\' | asset_url }}" width="%s" height="%s" alt="">Step %d, revealed %s</button>\n      </div>\n'
            % (m.group(1), herb, date, k, wide, k, w, h, n, date))
    return "{%- if pl_lit contains '" + k + "' -%}\n" + m.group(0) + "{%- else -%}\n" + dark + "{%- endif -%}\n"


s = rsub(s, r'      <div class="lpair" data-k="([0-3])">\n.*?\n      </div>\n', lab_pair, 4, f)

s = sub(s, '<button class="link" type="button" data-open="cleanser">Begin with Velvet Melt</button>',
        "{% if pl_lit contains 'cleanser' %}<button class=\"link\" type=\"button\" data-open=\"cleanser\">Begin with Velvet Melt</button>{% else %}<button class=\"link\" type=\"button\" data-step=\"cleanser\">Step 1, revealed {{ pl_fshort }}</button>{% endif %}", 1, f)
s = sub(s, '<p>One drop of Velvet Radiance, with 4% Kumkumadi.</p><button class="link" type="button" data-open="serum">See the serum</button>',
        "{% if pl_lit contains 'serum' %}<p>One drop of Velvet Radiance, with 4% Kumkumadi.</p><button class=\"link\" type=\"button\" data-open=\"serum\">See the serum</button>{% else %}<p>One drop of the serum, with Kumkumadi.</p><button class=\"link\" type=\"button\" data-step=\"serum\">Step 2, revealed {{ pl_fshort }}</button>{% endif %}", 1, f)
s = sub(s, '<button class="link" type="button" data-open="spf">See Radiance Veil</button>',
        "{% if pl_lit contains 'spf' %}<button class=\"link\" type=\"button\" data-open=\"spf\">See Radiance Veil</button>{% else %}<button class=\"link\" type=\"button\" data-step=\"spf\">Step 3, revealed {{ pl_fshort }}</button>{% endif %}", 1, f)
s = sub(s, '<p class="lead">Join the waitlist for first access and priority shipping at launch.</p>',
        "<p class=\"lead\">{% case pl_phase %}{% when 'full' %}Join the waitlist for first access and priority shipping at launch.{% when 'night' %}Cleanse, treat and protect arrive {{ pl_fday }}. Join the list and we’ll write the moment they’re here.{% else %}The first product is revealed {{ pl_nday }}. Join the list and we’ll write the moment it’s here.{% endcase %}</p>", 1, f)
wr(f, s)

# the reviews placeholder ("For skin that tells your story"): left out until the full launch, at the client's request
f = 'sections/lumiryaa-film.liquid'
s = rd(f)
voices = re.search(r'  <section class="voices".*?\n  </section>\n', s, re.S).group(0)
s = sub(s, voices, "{%- if pl_phase == 'full' -%}\n" + voices + "{%- endif -%}\n", 1, f)
wr(f, s)

# ---------- the film: worlds of products not yet revealed are skipped and never loaded ----------
f = 'assets/lumiryaa-film.js'
s = rd(f)
loop_line = re.search(r"  scenes\.forEach\(function\(s\)\{ var d = SEQ\[s\.id\][^;]*; if \(d && d\.loop\).*?\n", s).group(0)
s = sub(s, loop_line, loop_line + '''  // pre-launch: a product's world stays dark, and is never fetched, until the product is revealed (window.LUM_PL, from the layout)
  var PL_LIT = (window.LUM_PL && window.LUM_PL.lit) || ['cleanser','serum','spf','night'];
  var PL_KEY = {cleanser:'cleanser', serum:'serum', sunscreen:'spf', nightcream:'night', p_cleanser:'cleanser', p_serum:'serum', p_sunscreen:'spf', p_nightcream:'night'};
  function plLit(id){ return !PL_KEY[id] || PL_LIT.indexOf(PL_KEY[id]) > -1; }
  function plState(st){ return st < 3 || st > 6 || plLit(['cleanser','serum','sunscreen','nightcream'][st - 3]); }
  function plGap(a, b){ for (var s2 = a + 1; s2 < b; s2++) if (plState(s2)) return false; return true; }
  scenes.forEach(function(s){ if (!plLit(s.id)) { s.poster = null; s.vsrc = null; s.still = true; s.dark = true; } });
''', 1, f)
s = sub(s, "PROD_IDS.forEach(function(id){ if (SEQ[id]) scenes.push(", "PROD_IDS.forEach(function(id){ if (SEQ[id] && plLit(id)) scenes.push(", 1, f)
s = sub(s, "    totalBytes += s.total;\n", "    if (!s.dark) totalBytes += s.total;\n", 1, f)
s = sub(s, "    if (b === a + 1 && b >= 3) return {type:'world', dur:2400};", "    if (b > a && b >= 3 && plGap(a, b)) return {type:'world', dur:2400};", 1, f)
s = sub(s, "    b = clamp(b, 0, LAST);\n    if (F.tr || b === F.state) return false;",
        "    b = clamp(b, 0, LAST);\n    if (!plState(b)) { var pd = b > F.state ? 1 : -1; while (!plState(b)) b += pd; }\n    if (F.tr || b === F.state) return false;", 1, f)
wr(f, s)

# the page code names a product's film and pictures only once the product is revealed
f = 'assets/lumiryaa-film.js'
s = rd(f)
s = re.sub(r"(file:'seq/(?:cleanser|serum|sunscreen|nightcream)\.world\.webp', poster:)'img/[a-z_0-9]+\.webp'", r"\1null", s)
s = re.sub(r"var TURN_IMG = \{.*?\};", "var TURN_IMG = {};", s, count=1)
assert 'img/poster_' not in s.replace("'img/poster_tear_1.webp'", '') and 'img/pp_' not in s, f + ': a pack picture is still named'
wr(f, s)
f = 'sections/lumiryaa-film.liquid'
s = rd(f)
s = sub(s, "{% render 'lum-seq' %}", "{% render 'lum-seq', pl_lit: pl_lit %}", 1, f)
wr(f, s)

# ---------- FAQ answers that name a product not yet revealed (the night cream's names Radiance Veil) ----------
RV = "replace: 'Radiance Veil', 'our SPF step, revealed with the full ritual,'"
f = 'snippets/lum-data.liquid'
s = rd(f)
s = sub(s, "faq: {{ m.faq.value | json }}", "faq: {% if pl_phase == 'full' %}{{ m.faq.value | json }}{% else %}{{ m.faq.value | json | " + RV + " }}{% endif %}", 1, f)
wr(f, s)
f = 'sections/main-product.liquid'
s = rd(f)
s = sub(s, "          {% render 'lum-acc', title: q[0], body: q[1], para: true %}",
        "          {%- assign pl_a = q[1] -%}{%- unless pl_phase == 'full' -%}{%- assign pl_a = pl_a | " + RV + " -%}{%- endunless -%}\n          {% render 'lum-acc', title: q[0], body: pl_a, para: true %}", 1, f)
wr(f, s)
f = 'snippets/lum-meta.liquid'
s = rd(f)
s = sub(s, '{%- for q in m.faq.value -%}{ "@type": "Question", "name": {{ q[0] | strip_html | json }}, "acceptedAnswer": { "@type": "Answer", "text": {{ q[1] | strip_html | json }} } }',
        '{%- for q in m.faq.value -%}{%- assign pl_a = q[1] -%}{%- unless pl_phase == \'full\' -%}{%- assign pl_a = pl_a | ' + RV + ' -%}{%- endunless -%}{ "@type": "Question", "name": {{ q[0] | strip_html | json }}, "acceptedAnswer": { "@type": "Answer", "text": {{ pl_a | strip_html | json }} } }', 1, f)
wr(f, s)

f = 'sections/page-help.liquid'
s = rd(f)
s = sub(s, "                {% render 'lum-acc', title: qt, body: q[1], para: true %}",
        "                {%- assign pl_a = q[1] -%}{%- unless pl_phase == 'full' -%}{%- assign pl_a = pl_a | " + RV + " -%}{%- endunless -%}\n                {% render 'lum-acc', title: qt, body: pl_a, para: true %}", 1, f)
wr(f, s)
f = 'snippets/lum-meta.liquid'
s = rd(f)
s = sub(s, '{%- for q in p.metafields.lumiryaa.faq.value -%}{% unless first_q %},{% endunless %}{ "@type": "Question", "name": {{ q[0] | strip_html | json }}, "acceptedAnswer": { "@type": "Answer", "text": {{ q[1] | strip_html | json }} } }',
        '{%- for q in p.metafields.lumiryaa.faq.value -%}{%- assign pl_a = q[1] -%}{%- unless pl_phase == \'full\' -%}{%- assign pl_a = pl_a | ' + RV + ' -%}{%- endunless -%}{% unless first_q %},{% endunless %}{ "@type": "Question", "name": {{ q[0] | strip_html | json }}, "acceptedAnswer": { "@type": "Answer", "text": {{ pl_a | strip_html | json }} } }', 1, f)
wr(f, s)

# ---------- the site script's instant search hint ----------
f = 'assets/lum-site.js'
s = rd(f)
s = sub(s, "Try neem, retinol or SPF.</p>';", "' + ((window.LUM_PL && window.LUM_PL.phase !== 'full') ? 'Try neem, saffron or kumkumadi.' : 'Try neem, retinol or SPF.') + '</p>';", 1, f)
wr(f, s)

# ---------- the opening film: the banner video (see setup/apply_opening4.py; theme/ carries it too) ----------
from apply_opening4 import apply as apply_opening4
apply_opening4(OUT)

# ---------- the films' data: a world is named only once its product is revealed (after the step above, which reads it as JSON) ----------
f = 'snippets/lum-seq.liquid'
s = rd(f)
for wid, key in (('cleanser', 'cleanser'), ('serum', 'serum'), ('sunscreen', 'spf'), ('nightcream', 'night')):
    ent = re.search(r'"%s":\{[^{}]*\}' % wid, s).group(0)
    s = sub(s, ent, "{%- if pl_lit contains '" + key + "' -%}" + ent + '{%- else -%}"' + wid + '":{"loop":1,"n":1,"order":[0],"off":[0,0]}{%- endif -%}', 1, f)
wr(f, s)

# ---------- what differs from the live theme ----------
changed = []
for p in sorted(OUT.rglob('*')):
    if not p.is_file():
        continue
    rel = p.relative_to(OUT).as_posix()
    q = SRC / rel
    if not q.exists() or q.read_bytes() != p.read_bytes():
        changed.append(rel)
(ROOT / 'setup' / 'prelaunch_themes' / 'prelaunch.changed.json').write_text(json.dumps(changed, indent=1), encoding='utf-8')
print(len(changed), 'files differ from the live theme')
for c in changed:
    print(' ', c)
