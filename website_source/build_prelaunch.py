# Builds site.html (the pre-launch site) from index.html (the home page) without changing the home page.
import re
s = open('index.html', encoding='utf-8').read()
def once(a, b):
    global s
    assert s.count(a) == 1, (a[:60], s.count(a)); s = s.replace(a, b)
once('<link rel="stylesheet" href="assets/core.css">', '<link rel="stylesheet" href="assets/core.css">\n<link rel="stylesheet" href="assets/prelaunch.css">')
once('<script src="assets/site.js"></script>', '<script src="assets/site.js"></script>\n<script src="assets/prelaunch.js"></script>')
s, n = re.subn(r'(function go\(b\)\{\s*b = clamp\(b, 0, LAST\);)', r'\1 if (window.lumFix) b = clamp(window.lumFix(b, F.state), 0, LAST);', s)
assert n == 1, n
once('<title>Lumiryaa homepage</title>', '<title>Lumiryaa pre-launch site</title>\n<meta name="claude:search" content="The Lumiryaa skincare home page as it will run before launch: a countdown teaser, the banner at midnight on 1 January, the ritual shelf with product silhouettes revealed on their own days, and the Night Cream then the full range lighting up. Used inside the pre-launch walkthrough.">')
once('</body>', open('assets/hot-restore.html', encoding='utf-8').read().strip() + '\n</body>')
open('site.html', 'w', encoding='utf-8').write(s)
print('site.html built', len(s))
