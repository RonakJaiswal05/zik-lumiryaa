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
open('site.html', 'w', encoding='utf-8').write(s)
print('site.html built', len(s))
