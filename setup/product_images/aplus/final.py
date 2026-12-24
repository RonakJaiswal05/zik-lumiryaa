# finished pictures: real label where there is a pack, one gentle common finish, few words on three of the seven
import cv2,numpy as np,os,sys
from PIL import Image
from playwright.sync_api import sync_playwright
K={'night':'repair-reset-night-cream','cleanser':'velvet-melt-cleanser','serum':'velvet-radiance-serum','spf':'radiance-veil-moisturiser-spf'}
D='C:/Users/HP/OneDrive/Desktop/ZIK/lumiryaa/setup/product_images/out/aplus/'; os.makedirs(D,exist_ok=True)
want=sys.argv[1:] or [f'{p}_{i}' for p in K for i in range(1,8)]; W=[f'{p}_{i}' for p in K for i in (3,4,5,6)]
PACK=[p for p in want if os.path.exists('l_'+p+'.png')]
for p in want:
    im=cv2.imread(('l_' if p in PACK else '')+p+'.png'); im=cv2.resize(im,(2000,2000),interpolation=cv2.INTER_LANCZOS4) if im.shape[0]!=2000 else im
    f=im.astype(np.float32); f+=.35*(f-cv2.GaussianBlur(f,(0,0),1.4)); g=np.random.default_rng(abs(hash(p))%999).normal(0,1.5,(2000,2000,1)).astype(np.float32); f+=cv2.GaussianBlur(g,(0,0),.6)[...,None]*1.6
    cv2.imwrite('f_'+p+'.png',np.clip(f,0,255).astype(np.uint8))
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge',headless=True); pg=b.new_page(viewport={'width':2000,'height':2000}); any_w=[p for p in want if p in W]
    if any_w: pg.goto('file:///'+os.path.abspath('words.html').replace('\\','/')); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    for p in want:
        if p in W: pg.eval_on_selector('#'+p+' img','i=>i.decode()'); pg.wait_for_timeout(250); pg.locator('#'+p).screenshot(path='tmp_'+p+'.png'); im=Image.open('tmp_'+p+'.png'); 
        else: im=Image.open('f_'+p+'.png')
        k,n=p.split('_'); im.convert('RGB').save(D+f'{K[k]}-{n}.jpg',quality=93,subsampling=0)
        if p in W: im.close(); os.remove('tmp_'+p+'.png')
    b.close()
print('done',len(want))
