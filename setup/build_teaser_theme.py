# Builds theme_teaser/ (the countdown theme, 25 to 31 December) from theme/ (the live Lumiryaa theme).
# Every address renders the teaser section from the layout; page templates point at an empty section,
# so no product content is rendered. The policy pages keep their text. The password page is unchanged.
# Run from the project root: python setup/build_teaser_theme.py
import json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, OVER = ROOT / 'theme', ROOT / 'theme_teaser', ROOT / 'setup' / 'prelaunch_themes' / 'teaser'

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
for f in OVER.rglob('*'):
    if f.is_file():
        dst = OUT / f.relative_to(OVER)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)

(OUT / 'sections' / 'lum-blank.liquid').write_text('''{%- comment -%} The teaser theme renders nothing per page: the countdown comes from the layout. {%- endcomment -%}
{% schema %}
{ "name": "Hidden until launch", "settings": [ { "type": "paragraph", "content": "Until the site opens, every page shows the countdown." } ] }
{% endschema %}
''', encoding='utf-8')

blank = {"sections": {"main": {"type": "lum-blank", "settings": {}}}, "order": ["main"]}
for t in (OUT / 'templates').glob('*.json'):
    if t.name == 'password.json':
        continue
    t.write_text(json.dumps(blank, indent=2) + '\n', encoding='utf-8')

brand = '''{%- layout none -%}
# Lumiryaa

> Lumiryaa is an Indian skincare brand from Kota, Rajasthan. The site opens at midnight on 1 January 2027, India time. Product details are published on the site as each product is revealed.

- Company: TASV Cosmeceuticals Pvt. Ltd., 629-B, 1st Floor, Shastri Nagar, Dadabari, Kota, Rajasthan 324009.
- Approach: Ayurveda and clinical skin science in one ritual, with doses printed on the front of every pack.
- Sign up on the home page to hear the moment the site opens.
'''
for name in ('llms.txt.liquid', 'llms-full.txt.liquid'):
    p = OUT / 'templates' / name
    if p.exists():
        head = p.read_text(encoding='utf-8')
        keep = '{%- layout none -%}' in head
        p.write_text(brand if keep else brand.replace('{%- layout none -%}\n', ''), encoding='utf-8')

changed = []
for f in sorted(OUT.rglob('*')):
    if not f.is_file():
        continue
    rel = f.relative_to(OUT).as_posix()
    s = SRC / rel
    if not s.exists() or s.read_bytes() != f.read_bytes():
        changed.append(rel)
(ROOT / 'setup' / 'prelaunch_themes' / 'teaser.changed.json').write_text(json.dumps(changed, indent=1), encoding='utf-8')
print(len(changed), 'files differ from the live theme')
for c in changed:
    print(' ', c)
