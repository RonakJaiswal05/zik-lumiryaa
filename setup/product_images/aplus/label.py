# Puts the real print on a pack in a photograph that was made from the pack's own reference picture.
# 1 find the pack (feature match to the reference), 2 take the photograph's own print off, 3 lay the real print on, in the same light.
# python label.py <picture>... -> l_<picture>.png (2000 px) and a before/after crop c_<picture>.jpg
import cv2, numpy as np, sys, time
OUT=2000
M="C:/Users/HP/Downloads/Lumiryaa_By_Product/Lumiryaa_By_Product/"
SRC={'cleanser':M+'02_Velvet_Melt_Cleanser/01_Packshot_Front.png','serum':M+'01_Velvet_Radiance_Serum/01_Packshot_Front.png','spf':M+'03_Radiance_Veil_Moisturiser_SPF50/01_Packshot_Front.png',
 'night':'C:/Users/HP/OneDrive/Desktop/ZIK/lumiryaa/setup/product_images/src/jar_front.png'}
# where the print is on the reference (share of the picture): left, top, right, bottom
BOX={'cleanser':(.36,.14,.64,.72),'serum':(.34,.47,.655,.885),'spf':(.35,.155,.645,.70),'night':None}
UPRIGHT={'night_2','night_6','cleanser_2','spf_2','cleanser_6','serum_6','spf_6'}   # small packs: turn and size only, no tilt read into them
# fingers next to the print, never touched: left, top, right, bottom in the 2000 px picture
SHRINK={'cleanser_6':.968,'spf_2':.97}   # the print a touch narrower than the match says, clear of her finger
WIDE={'spf_2','cleanser_2','night_2','night_6'}   # the photograph's own print sat well away from the true one here: look further for it
ONLY={'cleanser_2':[(250,660),(700,660),(690,1140),(578,1215),(576,1480),(350,1480),(347,1160),(250,1140)],'spf_2':[(300,560),(640,560),(632,960),(588,1000),(588,1200),(341,1200),(338,1130),(335,1040),(333,860)]}   # nothing outside this outline is touched
KEEP={'cleanser_6':[(1150,1105,2000,1238),(1142,1238,2000,1348),(1118,1348,2000,1462),(1106,1462,2000,1620)],'spf_6':[(1144,1110,2000,1258),(1139,1258,2000,1620)],}
def nblur(v,w,s):
    """blur that only listens to pixels with weight (wide blurs are worked out small)"""
    h,wd=w.shape; w=w.astype(np.float32); vw=v*(w[...,None] if v.ndim==3 else w); f=int(max(1,s//5))
    if f>1: sz=(max(8,wd//f),max(8,h//f)); w=cv2.resize(w,sz,interpolation=cv2.INTER_AREA); vw=cv2.resize(vw,sz,interpolation=cv2.INTER_AREA)
    d=cv2.GaussianBlur(w,(0,0),s/f)+1e-5; o=cv2.GaussianBlur(vw,(0,0),s/f)/(d[...,None] if v.ndim==3 else d)
    return cv2.resize(o,(wd,h),interpolation=cv2.INTER_LINEAR) if f>1 else o
def ink(c,s):
    """how much lighter in green each pixel is than the red under it"""
    g=c[...,1]; lo=cv2.erode(cv2.GaussianBlur(g,(0,0),1),np.ones((s,s))); return g-cv2.GaussianBlur(lo,(0,0),s/2)
def ref(k):
    r=cv2.imread(SRC[k],cv2.IMREAD_UNCHANGED).astype(np.float32); H,W=r.shape[:2]; c=r[...,:3]
    if k=='night':
        al=r[...,3:]/255; c=c*al+np.array([172,184,196],np.float32)*(1-al); ys,xs=np.where(al[...,0]>.1); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); pack=(al[...,0]>.9).astype(np.uint8)
        box=(int(x0+.055*(x1-x0)),int(y0+.44*(y1-y0)),int(x1-.045*(x1-x0)),int(y0+.86*(y1-y0)))
    else:
        b=BOX[k]; box=(int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)); red=((c[...,2]-c[...,1])>60).astype(np.uint8); cs,_=cv2.findContours(red,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); pack=np.zeros_like(red); cv2.drawContours(pack,[max(cs,key=cv2.contourArea)],-1,1,-1)
    pack=cv2.erode(pack,np.ones((23,23))); x0,y0,x1,y1=box; m=np.zeros(c.shape[:2],np.float32); m[y0:y1,x0:x1]=1; m*=pack
    d=ink(c,41)*m; top=np.percentile(d[m>0],99.5); loc=cv2.dilate(np.minimum(d,top),np.ones((61,61))); loc=np.clip(cv2.GaussianBlur(loc,(0,0),20),.45*top,top); a=np.clip((d-.12*loc)/(.76*loc),0,1)
    n,lb,st,_=cv2.connectedComponentsWithStats((a>.05).astype(np.uint8))
    for q in range(1,n):
        if a[lb==q].max()<.6: a[lb==q]=0            # a shine, not print
    a*=cv2.dilate((a>.6).astype(np.float32),np.ones((7,7)))   # only what touches real print
    gold=((c[...,0]<.72*c[...,1])&(a>.35)).astype(np.uint8); gold=cv2.morphologyEx(gold,cv2.MORPH_OPEN,np.ones((2,2))); gold=(cv2.dilate(gold,np.ones((7,7)))>0).astype(np.float32) if k!='night' else np.zeros_like(a)
    return c,box,m,a,gold
def main(pic):
    t0=time.time(); k=pic.split('_')[0]; c,box,m,a,gold=ref(k); x0,y0,x1,y1=box
    im=cv2.imread(pic+'.png').astype(np.float32); im=cv2.resize(im,(OUT,OUT),interpolation=cv2.INTER_LANCZOS4 if im.shape[0]<OUT else cv2.INTER_AREA)
    # 1 match
    sift=cv2.SIFT_create(6000,contrastThreshold=.012); g8=lambda v:cv2.createCLAHE(3,(8,8)).apply(np.clip(v[...,1],0,255).astype(np.uint8))
    K1,D1=sift.detectAndCompute(g8(c),(cv2.dilate(m,np.ones((9,9)))*255).astype(np.uint8)); K2,D2=sift.detectAndCompute(g8(im),None)
    q=[p for p,r in cv2.FlannBasedMatcher(dict(algorithm=1,trees=5),dict(checks=80)).knnMatch(D1,D2,k=2) if p.distance<.78*r.distance]
    P=np.float32([K1[t.queryIdx].pt for t in q]); Q=np.float32([K2[t.trainIdx].pt for t in q])
    if pic in UPRIGHT: A2,ok=cv2.estimateAffinePartial2D(P,Q,ransacReprojThreshold=14,maxIters=20000,confidence=.999); i_=ok.ravel()>0
    if pic in UPRIGHT:   # width and height each on their own: a pack that stands straight, with no tilt
        ax,bx_=np.polyfit(P[i_,0],Q[i_,0],1); ay,by=np.polyfit(P[i_,1],Q[i_,1],1); k_=SHRINK.get(pic,1); mx=(x0+x1)/2; bx_+=ax*mx*(1-k_); ax*=k_; Hm=np.array([[ax,0,bx_],[0,ay,by],[0,0,1]],np.float64)
    else: Hm,ok=cv2.findHomography(P,Q,cv2.USAC_MAGSAC,5,maxIters=20000,confidence=.9999)
    n=int(ok.sum()) if ok is not None else 0
    if n<12: print(pic,'NO MATCH',len(q),n); return
    cor=lambda F:cv2.perspectiveTransform(np.float32([[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]]),F)[0]
    b=cor(Hm); sc=float(np.linalg.norm(b[2]-b[0])/np.hypot(x1-x0,y1-y0)); pd=int(60*sc+30)
    X0,Y0=np.maximum(b.min(0)-pd,0).astype(int); X1,Y1=np.minimum(b.max(0)+pd,OUT).astype(int); T=np.array([[1,0,-X0],[0,1,-Y0],[0,0,1]],np.float64); Hc=T@Hm
    whole=im; im=im[Y0:Y1,X0:X1].copy(); hh,ww=im.shape[:2]; di=ink(im,max(15,int(41*sc)|1)); tgt=np.clip(di/max(np.percentile(di,98.5),1),0,1).astype(np.float32)
    # finer: line the two prints up, worked out at most 640 px wide
    z=min(1.,640/ww); Z=np.diag([z,z,1.]); tw=(int(ww*z),int(hh*z)); ts=cv2.resize(tgt,tw,interpolation=cv2.INTER_AREA); cc=-1; Hz=Z@Hc; a1=cv2.GaussianBlur(a,(0,0),max(.5,.45/(z*sc)))
    mt=cv2.MOTION_EUCLIDEAN if pic in UPRIGHT else cv2.MOTION_HOMOGRAPHY
    for s in (() if pic in UPRIGHT else (4,1.2)):
        try:
            D=np.eye(3,dtype=np.float32) if mt==cv2.MOTION_HOMOGRAPHY else np.eye(2,3,dtype=np.float32)
            cc,D=cv2.findTransformECC(cv2.GaussianBlur(ts,(0,0),s),cv2.GaussianBlur(cv2.warpPerspective(a1,Hz,tw),(0,0),s),D,mt,(3,60,1e-5)); D=D if D.shape[0]==3 else np.vstack([D,[0,0,1]]); Hz=np.linalg.inv(D.astype(np.float64))@Hz
        except cv2.error: pass
    F=np.linalg.inv(Z)@Hz
    # draw the real print large and bring it down, so its edges stay clean
    ss=3; S=np.diag([ss,ss,1.]); a2=cv2.GaussianBlur(a,(0,0),max(.01,.30/max(sc,.05)-.3)) if sc<.8 else a
    A=np.clip(cv2.resize(cv2.warpPerspective(a2,S@F,(ww*ss,hh*ss),flags=cv2.INTER_CUBIC),(ww,hh),interpolation=cv2.INTER_AREA),0,1); Gd=cv2.warpPerspective(gold,F,(ww,hh)); reg=cv2.warpPerspective(m,F,(ww,hh))
    t=np.percentile(di[A>.8],80)
    if k=='night' and pic!='night_2':   # the scrap of wrapped print at the jar's right edge is too small to be true: take it off
        w0=x1-x0; e=np.zeros_like(m); e[int(y0-.02*(y1-y0)):int(y0+.62*(y1-y0)),int(x1+.012*w0):int(x1+.075*w0)]=1; e=cv2.warpPerspective(e,F,(ww,hh))>.5
        e=cv2.dilate(((di>.10*t)&e).astype(np.uint8),np.ones((7,7)))
        if 0<e.sum()<9000: im=cv2.inpaint(np.clip(im,0,255).astype(np.uint8),e,4,cv2.INPAINT_TELEA).astype(np.float32)
    # 2 the photograph's own print off: print has hard edges, so only marks near the true print or as light as print count
    dl=lambda r:cv2.dilate((A>.08).astype(np.uint8),np.ones((2*int(r)+1,)*2))>0
    own=((reg>.5)&(((di>.14*t)&dl(6+6*sc))|((di>(.33 if pic in WIDE else .5)*t)&dl(80 if pic in WIDE else 20+25*sc)))).astype(np.uint8); own=cv2.dilate(own,np.ones((13,13) if pic in WIDE else (7,7))); hole=np.maximum(own,dl(3).astype(np.uint8)).astype(np.float32)
    for l_,t_,r_,b_ in KEEP.get(pic,[]): hole[max(t_-Y0,0):max(b_-Y0,0),max(l_-X0,0):max(r_-X0,0)]=0
    if pic in ONLY:
        o_=np.zeros((hh,ww),np.uint8); cv2.fillPoly(o_,[np.array([(x-X0,y-Y0) for x,y in ONLY[pic]],np.int32)],1); hole*=o_
    if k=='night' and pic in WIDE: hole=cv2.dilate(hole,np.ones((9,9)))
    if False:   # frosted glass: a smooth skin stretched over the hole from all its edges
        hole=cv2.dilate(hole,np.ones((9,9))); z_=4; sm=cv2.resize(cv2.GaussianBlur(im,(0,0),2),(ww//z_,hh//z_),interpolation=cv2.INTER_AREA); hm=cv2.resize(hole,(ww//z_,hh//z_),interpolation=cv2.INTER_AREA)>.02; hm=cv2.dilate(hm.astype(np.uint8),np.ones((3,3)))>0
        w_=1-hm.astype(np.float32); u=nblur(sm,w_,40/z_*2); u[~hm]=sm[~hm]
        for _ in range(1500): v_=cv2.blur(u,(3,3)); u[hm]=v_[hm]
        fill=cv2.resize(cv2.GaussianBlur(u,(0,0),1),(ww,hh),interpolation=cv2.INTER_CUBIC)
    else:
        s=11 if k=='night' and pic in WIDE else max(5,9*sc); f=np.clip(cv2.GaussianBlur(1-hole,(0,0),s)/.05,0,1)[...,None]; fill=nblur(im,1-hole,s)*f+nblur(im,1-hole,s*4)*(1-f)
    hs=cv2.GaussianBlur(hole,(0,0),1.6)[...,None]; gr=im-cv2.GaussianBlur(im,(0,0),1.6); q_=(reg>.5)&(hole<.5); sd=min(2.6,np.sqrt(np.median(gr[q_]**2))*1.5) if q_.sum()>500 else 1.2
    nz=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(hh,ww)).astype(np.float32),(0,0),.8); nz=(nz/nz.std()*sd)[...,None]; clean=im*(1-hs)+(fill+nz)*hs
    # 3 the real print, coloured and lit as the photograph's was
    core=np.clip((di/t-.72)/.25,0,1)**2*(cv2.GaussianBlur(A,(0,0),3)>.15); gg=cv2.GaussianBlur(Gd,(0,0),2); isg=(gg>.5)&(im[...,0]<.78*im[...,1]); col=np.zeros_like(im); tint=np.float32([.55,.83,1.06])
    for sel,wt in ((isg,gg),((gg<.2)&(im[...,0]>.55*im[...,1]),1-gg)):
        w=core*sel; lost=wt is gg and (w.sum()<=40 or (k=='serum' and sc<.56))   # gold too fine here to read off the photograph: the ivory's light, in the real gold's tint
        w=core*(gg<.2) if lost else w if w.sum()>40 else core; mean=(im*w[...,None]).sum((0,1))/w.sum(); g_=cv2.GaussianBlur(w,(0,0),45*sc+15)[...,None]; near=g_/(g_+.004); col+=(nblur(im,w,45*sc+15)*near+mean*(1-near))*(tint if lost else 1)*wt[...,None]
    A=(cv2.GaussianBlur(A,(0,0),.5)**(.82 if sc<.65 else 1))[...,None]*.98; out=clean*(1-A)+(col+nz*.6)*A; r=whole.copy(); r[Y0:Y1,X0:X1]=out
    cv2.imwrite('l_'+pic+'.png',np.clip(r,0,255).astype(np.uint8))
    o=np.hstack([whole[Y0:Y1,X0:X1],np.full((hh,10,3),255,np.float32),out]); z=min(1700/o.shape[1],1100/hh); cv2.imwrite('c_'+pic+'.jpg',cv2.resize(np.clip(o,0,255).astype(np.uint8),None,fx=z,fy=z,interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC),[1,92])
    print(pic,'matched',n,'of',len(q),'scale %.2f'%sc,'fit %.3f'%cc,'box',cor(np.linalg.inv(T)@F).round().astype(int).tolist(),'%.0fs'%(time.time()-t0),flush=True)
if __name__=='__main__':
    for p in sys.argv[1:]: main(p)
