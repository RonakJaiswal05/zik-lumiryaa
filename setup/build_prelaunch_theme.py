# Builds theme_prelaunch/ (the site from 1 January) from theme/ (the live Lumiryaa theme).
# Phases, from Theme settings > Launch (automatic by default):
#   brand  1 Jan 00:00 to 8 Jan noon   the site is open; no product is shown, only its step, Ayurvedic ingredient and benefits
#   night  8 Jan noon to 15 Jan noon   Repair & Reset is revealed everywhere: shelf, its world in the film, lab, shop, its page
#   full   from 15 Jan noon            the live theme as it is
# The homepage leaves out the films, names and links of products not yet revealed.
# Run from the project root: python setup/build_prelaunch_theme.py
import os
import json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, OVER = ROOT / 'theme', ROOT / 'theme_prelaunch', ROOT / 'setup' / 'prelaunch_themes' / 'prelaunch'

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns('*legacy-test*'))
for f in OVER.rglob('*'):
    if f.is_file():
        dst = OUT / f.relative_to(OVER)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)


def rd(rel):
    return (OUT / rel).read_text(encoding='utf-8')


def wr(rel, s):
    (OUT / rel).write_text(s, encoding='utf-8')


# PL_LAX=1 lists every patch that no longer fits instead of stopping at the first. Never push what a lax run wrote:
# a patch that did not fit is a product shown before its reveal.
LAX, MISSED = os.environ.get('PL_LAX') == '1', []


def sub(s, old, new, n=1, where=''):
    c = s.count(old)
    if LAX and c != n:
        MISSED.append(f'{where}: expected {n} of {old[:90]!r}, found {c}')
        return s
    assert c == n, f'{where}: expected {n} of {old[:70]!r}, found {c}'
    return s.replace(old, new)


def rsub(s, pat, fn, n, where=''):
    out, c = re.subn(pat, fn, s, flags=re.S)
    if LAX and c != n:
        MISSED.append(f'{where}: expected {n} matches of {pat[:90]!r}, found {c}')
        return s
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
      assign pl_jr = 'brand,night,full'
    when 'night'
      assign pl_lit = 'night' | split: ','
      assign pl_jr = 'brand,night'
    else
      assign pl_lit = 'none' | split: ','
      assign pl_jr = 'brand'
  endcase
-%}
'''
# Every article says when it may be read: lumiryaa.reveal is brand, night or full. One without it names every product, so it
# waits for the full ritual. Publishing an article early in the admin does not show it early.
ART = "{%- assign pl_rv = a.metafields.lumiryaa.reveal.value | default: 'full' -%}{%- unless pl_jr contains pl_rv -%}{%- continue -%}{%- endunless -%}"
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
        {"type": "paragraph", "content": "Each product appears on the site at its reveal time. Until then the shelf, the shop and its page show a silhouette, the date and the waitlist, and nothing about what it is."},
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

# previews of each phase on the unpublished theme: add ?view=brand, ?view=night or ?view=full to the homepage, the shop, the
# Journal, an article, a product, search or the bag. The published theme ignores them.
for kind in ('index', 'collection', 'blog', 'article', 'product', 'search', 'cart'):
    for v in ('brand', 'night', 'full'):
        wr(f'templates/{kind}.{v}.json', rd(f'templates/{kind}.json'))

# ---------- layout ----------
f = 'layout/theme.liquid'
s = rd(f)
# a ?view= preview is the same kind of page: body classes, styles and scripts must not notice it
s = sub(s, "    if template.suffix != blank\n", "    assign pl_view = false\n    case template.suffix\n      when 'brand', 'night', 'full'\n        assign pl_view = true\n    endcase\n    if template.suffix != blank and pl_view == false\n", 1, f)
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
      elsif template.name == 'article'
        assign pl_rv = article.metafields.lumiryaa.reveal.value | default: 'full'
        unless pl_jr contains pl_rv
          assign pl_sealed = true
        endunless
      elsif template.name == 'blog'
        assign pl_sealed = true
        for a in blog.articles
          assign pl_rv = a.metafields.lumiryaa.reveal.value | default: 'full'
          if pl_jr contains pl_rv
            assign pl_sealed = false
            break
          endif
        endfor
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
s = sub(s, "    {%- else -%}{{ page_title }}", "    {%- elsif template.name == 'collection' and pl_phase != 'full' -%}Shop | {{ shop.name }}\n    {%- else -%}{{ page_title }}", 1, f)
s = sub(s, "    assign meta_desc = meta_desc | default: settings.brand_description | strip_html | strip_newlines | strip\n",
        "    assign meta_desc = meta_desc | default: settings.brand_description | strip_html | strip_newlines | strip\n    if pl_sealed\n      assign meta_desc = settings.brand_description | strip_html | strip_newlines | strip\n    endif\n", 1, f)
s = sub(s, "  {% render 'lum-meta', meta_desc: meta_desc %}",
        "  {%- if pl_sealed -%}<meta name=\"robots\" content=\"noindex\">{%- else -%}{% render 'lum-meta', meta_desc: meta_desc, pl_phase: pl_phase, pl_lit: pl_lit, pl_jr: pl_jr %}{%- endif -%}", 1, f)
s = sub(s, "  {%- endif -%}\n  </style>", "  {%- endif -%}\n  {% render 'lum-css-prelaunch' %}\n  </style>", 1, f)
s = sub(s, "  {% render 'lum-data' %}",
        "  <script>window.LUM_PL = { phase: {{ pl_phase | json }}, lit: {{ pl_lit | json }}, next: {{ pl_next }}, night: {{ pl_night }}, full: {{ pl_full }}, fresh: {% if pl_now < pl_until %}true{% else %}false{% endif %} };</script>\n  {% render 'lum-data', pl_phase: pl_phase, pl_lit: pl_lit %}", 1, f)
s = sub(s, "  <script src=\"{{ 'lum-site.js' | asset_url }}\" defer></script>",
        '''  {%- unless pl_phase == 'full' -%}
    {%- assign pl_day = pl_next | date: '%A %-d %B, %-l %P' -%}
    <template id="pl-card"><h3 id="pl-card-h">{% if pl_phase == 'night' %}Three are still sealed{% else %}Four, sealed{% endif %}</h3><p class="pl-note">{% if pl_phase == 'night' %}They open {% else %}The first opens {% endif %}{{ pl_day }}.</p>{% render 'lum-wait', fid: 'w-card' %}</template>
    {%- if pl_phase == 'brand' and page_kind != 'page.waitlist' and template.name != 'cart' -%}<div class="pl-bar" id="plBar" inert><span>First reveal, {{ pl_next | date: '%-d %B' }}</span><button class="pl-btn" type="button" data-step>Join the waitlist</button></div>{%- endif -%}
  {%- endunless -%}
  <script src="{{ 'lum-site.js' | asset_url }}" defer></script>
  <script src="{{ 'lum-prelaunch.js' | asset_url }}" defer></script>''', 1, f)
wr(f, s)

# ---------- product data for the site script ----------
f = 'snippets/lum-data.liquid'
s = rd(f)
s = sub(s, "{%- assign lit = 'cleanser,serum,spf,night,ritual' | split: ',' -%}\n{% render 'lum-demo', lit: lit %}", "{% render 'lum-demo', lit: pl_lit %}", 1, f)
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
# before anything is on sale the shop column is the waitlist
s = sub(s, '    <div class="ft-col"><h3>Shop</h3><ul>\n', "    <div class=\"ft-col\"><h3>{% if pl_phase == 'brand' %}The launch{% else %}Shop{% endif %}</h3><ul>\n{%- if pl_phase == 'brand' -%}<li><a href=\"/#waitlist\">Join the waitlist</a></li>{%- endif -%}\n", 1, f)
s = sub(s, '<li><a href="{{ routes.all_products_collection_url }}">Shop all</a></li>', "{% unless pl_phase == 'brand' %}<li><a href=\"{{ routes.all_products_collection_url }}\">Shop all</a></li>{% endunless %}", 1, f)
s = sub(s, '    <div><h3>Shop</h3>\n', "    <div><h3>{% if pl_phase == 'brand' %}The launch{% else %}Shop{% endif %}</h3>\n{%- if pl_phase == 'brand' -%}<a href=\"/#waitlist\">Join the waitlist</a>{%- endif -%}\n", 1, f)
s = sub(s, '<a href="{{ routes.all_products_collection_url }}">Shop all</a>{%- if pages', "{% unless pl_phase == 'brand' %}<a href=\"{{ routes.all_products_collection_url }}\">Shop all</a>{% endunless %}{%- if pages", 1, f)
s = sub(s, '      <a href="{{ u_ritual }}">The Ritual</a>', "      {%- if pl_phase == 'full' %}<a href=\"{{ u_ritual }}\">The Ritual</a>{% endif -%}", 1, f)
wr(f, s)

# ---------- header: until something is on sale there is no shop and no bag, there is the waitlist ----------
f = 'sections/header.liquid'
s = head(rd(f))
JOIN = "{%- if pl_phase == 'brand' -%}<button class=\"pl-join\" type=\"button\" data-step>Join the waitlist</button>{%- endif -%}"
s = sub(s, '    <a href="{{ routes.all_products_collection_url }}">Shop</a>\n    <a href="{{ ritual_url }}">The Ritual</a>\n', "    {%- unless pl_phase == 'brand' %}\n    <a href=\"{{ routes.all_products_collection_url }}\">Shop</a>{% endunless -%}\n    {%- if pl_phase == 'full' %}\n    <a href=\"{{ ritual_url }}\">The Ritual</a>{% endif %}\n", 1, f)
s = rsub(s, r'(<a class="nicon" href="\{\{ routes\.account_url \}\}".*?</a>)(<button class="bag"[^>]*data-bag.*?</button>)', lambda m: "{%- unless pl_phase == 'brand' -%}" + m.group(1) + m.group(2) + "{%- endunless -%}" + JOIN, 1, f)
s = sub(s, "        {%- for link in main_menu.links -%}\n", '''        {%- for link in main_menu.links -%}
          {%- if pl_phase == 'brand' and link.url contains '/collections' -%}{%- continue -%}{%- endif -%}
          {%- if pl_phase != 'full' and link.url contains '/products/' -%}{%- continue -%}{%- endif -%}
''', 1, f)
s = rsub(s, r'(      <a class="ic hd-acc".*?</a>\n      <button class="ic hd-bag".*?</button>\n)', lambda m: "      {%- unless pl_phase == 'brand' %}\n" + m.group(1) + "      {%- endunless %}\n      " + JOIN + "\n", 1, f)
s = sub(s, "      {%- for link in mobile_menu.links -%}", "      {%- for link in mobile_menu.links -%}{%- if pl_phase == 'brand' and link.url contains '/collections' -%}{%- continue -%}{%- endif -%}{%- if pl_phase != 'full' and link.url contains '/products/' -%}{%- continue -%}{%- endif -%}", 1, f)
s = sub(s, "{{ section.settings.announcement | replace: '[free_from]', free_from }}", "{% if pl_phase == 'brand' %}The first of the four opens {{ pl_night | date: '%A %-d %B, %-l %P' }}{% else %}{{ section.settings.announcement | replace: '[free_from]', free_from }}{% endif %}", 1, f)
wr(f, s)

# ---------- shop ----------
LAUNCH = r"\{%- comment -%\} launch \{%- endcomment -%\}.*?\{%- comment -%\} /launch \{%- endcomment -%\}\n"
f = 'sections/main-collection.liquid'
s = rd(f)
s = rsub(s, LAUNCH, lambda m: HEAD + "{%- assign phase = pl_phase -%}{%- assign lit = pl_lit -%}\n{%- if pl_phase == 'brand' -%}\n  {% render 'lum-sealed', k: 'all', pl_night: pl_night, pl_full: pl_full, pl_phase: pl_phase, pl_lit: pl_lit %}\n{%- else -%}\n", 1, f)
s = sub(s, "    {%- comment -%} still to come {%- endcomment -%}\n", '    ' + SOON + '\n', 1, f)
s = sub(s, '{% schema %}', '{%- endif -%}\n{% schema %}', 1, f)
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
  {% render 'lum-sealed', k: pl_k, pl_night: pl_night, pl_full: pl_full, pl_phase: pl_phase, pl_lit: pl_lit %}
{%- else -%}
{%- capture icon_minus -%}''', 1, f)
s = sub(s, "      {%- endfor -%}\n    </div></div></section>\n\n  {% render 'lum-pdp-faq'", "      {%- endfor -%}\n    </div></div></section>\n  " + SOON + "\n\n  {% render 'lum-pdp-faq'", 1, f)
s = sub(s, '{% schema %}', '{%- endif -%}\n{% schema %}', 1, f)
wr(f, s)

# ---------- search, 404, help, ingredients, founders ----------
f = 'sections/main-search.liquid'
s = head(rd(f))
s = skip_tag(s, '{%- for p in prods -%}', 1, f)
s = skip_tag(s, '        {%- for p in collections.all.products -%}', 1, f)
s = sub(s, "        assign others = search.results | where: 'object_type', 'article'\n",
        "        assign others = search.results | where: 'object_type', 'article'\n", 1, f)
s = sub(s, "{%- for a in others -%}", "{%- for a in others -%}" + ART, 1, f)
s = sub(s, "      {%- if others.size > 0 or pages_found.size > 0 -%}", "      {%- assign pl_found = false -%}{%- for a in others -%}" + ART + "{%- assign pl_found = true -%}{%- endfor -%}\n      {%- if pl_found or pages_found.size > 0 -%}", 1, f)
s = sub(s, 'placeholder="Try neem, retinol or SPF"', "placeholder=\"{% if pl_phase == 'full' %}Try neem, retinol or SPF{% else %}Search the Journal{% endif %}\"", 1, f)
s = sub(s, 'Try neem, retinol or SPF.', "{% if pl_phase == 'full' %}Try neem, retinol or SPF.{% else %}Try skin barrier or patch test.{% endif %}", 1, f)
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

from prelaunch_store_pages import store_pages
store_pages(rd, wr, head, skip_tag, skip_liquid)

# the terms name the night cream in one sentence: said without its name until it is out
f = 'sections/main-page-policy.liquid'
s = head(rd(f))
s = sub(s, "  assign parts = page.content | split: '<section id=\"'\n", '''  assign pl_body = page.content
  unless pl_lit contains 'night'
    assign pl_body = pl_body | replace: 'Repair &amp; Reset Night Cream contains Retinol and is', 'Our night step is'
    assign lede = lede | replace: 'Repair & Reset Night Cream', 'our night step'
  endunless
  assign parts = pl_body | split: '<section id="'
''', 1, f)
s = sub(s, '{{ page.content }}', '{{ pl_body }}', 1, f)
wr(f, s)

f = 'sections/page-ingredients.liquid'
s = head(rd(f))
s = skip_tag(s, '      {%- for p in collections.all.products -%}', 1, f)
s = sub(s, '  </div>\n  <div style="height:72px"></div>\n</div>', '  </div>\n  ' + SOON + '\n  <div style="height:72px"></div>\n</div>', 1, f)
wr(f, s)

# ---------- the Journal opens article by article ----------
SEALED = "{%- else -%}\n  {% render 'lum-sealed-journal', pl_full: pl_full, pl_night: pl_night, pl_rv: pl_rv %}\n{%- endif -%}\n"
f = 'sections/main-article.liquid'
s = rd(f)
s = sub(s, "  assign jr_open = 'brand,night,full'\n", "  assign jr_open = pl_jr\n", 1, f)
i = s.index('{% schema %}')
s = HEAD + "{%- assign pl_rv = article.metafields.lumiryaa.reveal.value | default: 'full' -%}\n{%- if pl_jr contains pl_rv -%}\n" + s[:i] + SEALED + s[i:]
wr(f, s)
f = 'sections/main-blog.liquid'
s = rd(f)
s = sub(s, "  assign jr_open = 'brand,night,full'\n", "  assign jr_open = pl_jr\n", 1, f)
i = s.index('{% schema %}')
s = HEAD + "{%- assign pl_any = false -%}{%- for a in blog.articles -%}" + ART + "{%- assign pl_any = true -%}{%- break -%}{%- endfor -%}{%- assign pl_rv = blank -%}\n{%- if pl_any -%}\n" + s[:i] + SEALED + s[i:]
wr(f, s)
f = 'snippets/lum-meta.liquid'
s = rd(f)
s = rsub(s, r"\{%- for a in blog\.articles limit: 20 -%\}(\{ \"@type\": \"BlogPosting\".*?\})\{% unless forloop\.last %\},\{% endunless %\}\{%- endfor -%\}",
         lambda m: "{%- assign pl_n = 0 -%}{%- for a in blog.articles limit: 40 -%}" + ART + "{% if pl_n > 0 %},{% endif %}" + m.group(1) + "{%- assign pl_n = pl_n | plus: 1 -%}{%- endfor -%}", 1, f)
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
# theme/sections/lumiryaa-film.liquid already holds every phase; it only needs to be told the date's.
f = 'sections/lumiryaa-film.liquid'
s = rd(f)
s = rsub(s, r"\{%- comment -%\} launch \{%- endcomment -%\}.*?\{%- comment -%\} /launch \{%- endcomment -%\}\n", lambda m: HEAD + '''{%- liquid
  assign phase = pl_phase
  assign lit = pl_lit
  assign nday = pl_night | date: '%A %-d %B, %-l %P'
  assign fday = pl_full | date: '%A %-d %B, %-l %P'
  assign nshort = pl_night | date: '%-d %b'
  assign fshort = pl_full | date: '%-d %b'
-%}
''', 1, f)
s = sub(s, "    {%- for a in blogs['journal'].articles -%}\n", "    {%- for a in blogs['journal'].articles -%}\n      " + ART + "\n", 1, f)
wr(f, s)

# ---------- FAQ answers that name a product not yet revealed (the night cream's names Radiance Veil) ----------
RV = "replace: 'Radiance Veil', 'our SPF step, revealed with the full ritual,'"
f = 'snippets/lum-data.liquid'
s = rd(f)
s = sub(s, "faq: {{ m.faq.value | json }}", "faq: {% if pl_phase == 'full' %}{{ m.faq.value | json }}{% else %}{{ m.faq.value | json | " + RV + " }}{% endif %}", 1, f)
wr(f, s)
f = 'snippets/lum-pdp-faq.liquid'
s = head(rd(f))
s = sub(s, "      {%- assign ans = q[1] -%}\n",
        "      {%- assign ans = q[1] -%}{%- unless pl_phase == 'full' -%}{%- assign ans = ans | " + RV + " -%}{%- endunless -%}\n", 1, f)
wr(f, s)
f = 'snippets/lum-meta.liquid'
s = rd(f)
s = sub(s, "  assign og_title = page_title\n", "  assign og_title = page_title\n  if template.name == 'collection' and pl_phase != 'full'\n    assign og_title = 'Shop ' | append: shop.name\n  endif\n", 1, f)
s = sub(s, "    assign og_img = 'share_ritual.jpg' | asset_url\n", "    assign og_img = 'share_open.jpg' | asset_url\n    if pl_phase == 'full'\n      assign og_img = 'share_ritual.jpg' | asset_url\n    endif\n", 1, f)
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

# ---------- Our story: the way on to the ritual opens with the full reveal ----------
f = 'sections/page-story.liquid'
s = rd(f)
L = """<a class="st-lnk" href="{% render 'lum-url', k: 'ritual' %}">See the ritual</a>"""
s = sub(s, L, "{%- if pl_phase == 'full' -%}" + L + "{%- endif -%}", 1, f)
s = sub(s, "{%- if st_set.id != blank -%}", "{%- if pl_phase == 'full' and st_set.id != blank -%}", 1, f)
wr(f, head(s))

# ---------- the site script's instant search hint ----------
f = 'assets/lum-site.js'
s = rd(f)
s = sub(s, "Try neem, retinol or SPF.</p>';", "' + ((window.LUM_PL && window.LUM_PL.phase !== 'full') ? 'Try skin barrier or patch test.' : 'Try neem, retinol or SPF.') + '</p>';", 1, f)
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
for m in MISSED:
    print('MISSED', m)
