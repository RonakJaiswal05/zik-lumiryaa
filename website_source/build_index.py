import json, os
d5 = json.load(open('/home/claude/site2/pub/seq/index5.json'))
seq = {'opening': d5['opening']}
for w, k in [('cleanser','cleanser'),('serum','serum'),('sunscreen','spf'),('nightcream','night')]:
    seq[w] = {'loop':1, 'video':'vid/w_%s.mp4' % k, 'video_m':'vid/w_%s_m.mp4' % k, 'poster':'img/w_%s.webp' % k, 'n':1, 'order':[0], 'off':[0,0]}
lm = '/home/claude/store/pub/seq/labs.json'
if os.path.exists(lm): seq.update(json.load(open(lm)))
s = open('/home/claude/store/pub/home.src.html').read()
open('/home/claude/store/pub/index.html','w').write(s.replace('/*__SEQ__*/null', json.dumps(seq, separators=(',',':'))))
print('index built', list(seq.keys()))
