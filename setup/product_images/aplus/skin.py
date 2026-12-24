# calmer skin on the hand: the coarse, sharpened relief is taken down, the folds at the knuckles and the light stay
import cv2,numpy as np
i=cv2.imread('../ap2/l_serum_6.png' if False else 'l_serum_6.png'); H=2000
poly=np.array([[600,1650],[660,1500],[790,1430],[1000,1340],[1300,1230],[1700,1230],[1999,1160],[1999,1640],[1800,1650],[1650,1740],[1200,1770],[1080,1720],[900,1690],[720,1730]],np.int32)
gc=np.full((1000,1000),cv2.GC_BGD,np.uint8); cv2.fillPoly(gc,[poly//2],cv2.GC_PR_FGD); s=cv2.resize(i,(1000,1000),interpolation=cv2.INTER_AREA)
hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV); inner=cv2.erode((gc==3).astype(np.uint8),np.ones((41,41)))>0; gc[inner&(hsv[...,2]<235)]=cv2.GC_FGD
cv2.grabCut(s,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); m=((gc==1)|(gc==3)).astype(np.uint8)
lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(int); nail=((s[...,2]<150)&(s[...,1]<62)).astype(np.uint8); nail=cv2.dilate(cv2.morphologyEx(nail,cv2.MORPH_OPEN,np.ones((5,5))),np.ones((9,9)))
drop=np.zeros_like(m); cv2.ellipse(drop,(761,688),(27,21),0,0,360,1,-1)                       # the drop of serum
br=np.zeros_like(m); cv2.fillPoly(br,[np.array([[925,590],[999,590],[999,800],[960,800],[948,700]],np.int32)],1)   # the bangle and beyond
m=m*(1-nail)*(1-drop)*(1-br); m=cv2.erode(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))),np.ones((5,5))); M=cv2.GaussianBlur(cv2.resize(m.astype(np.float32),(H,H)),(0,0),5)[...,None]
f=i.astype(np.float32); base=f.copy()
def guided(I,p,r,e):
    b=lambda x:cv2.boxFilter(x,-1,(2*r+1,2*r+1)); a=(b(I*p)-b(I)*b(p))/(b(I*I)-b(I)**2+e); c=b(p)-a*b(I); return b(a)*I+b(c)
g=f.mean(2); 
sm=np.dstack([guided(g/255,f[...,k]/255,9,.0011)*255 for k in range(3)])          # small relief away, folds and edges kept
out=sm+.24*(f-sm); n=np.random.default_rng(5).normal(0,1,(H,H)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.9); out+=(n/n.std()*1.5)[...,None]
r=np.clip(f*(1-M)+out*M,0,255).astype(np.uint8); cv2.imwrite('l_serum_6s.png',r)
t=(f*(1-.45*M)+np.array([60,200,60])*.45*M).clip(0,255).astype(np.uint8)
c=lambda q:q[1050:1800,550:2000]; cv2.imwrite('skin.jpg',np.vstack([c(r),c(t)]),[1,91])
