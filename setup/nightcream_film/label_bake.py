# How assets/label_mask.png got its sizes: the print of make_label.py, each line scaled and moved to match the real jar
# (camera and label fitted to refs/jar_photos p07 and p02 together, 24 Dec 2026; scale x, scale y, move x mm, move y mm):
#   blender -b --factory-startup -P label_bake.py -- <flat label in> <label out> <blocks.npy> 0.965 0.96 -0.62 -0.84
import bpy, numpy as np, math, sys
A=sys.argv[sys.argv.index('--')+1:]; src,dst,blk=A[:3]; tag=[float(v) for v in A[3:7]]
im=bpy.data.images.load(src); im.colorspace_settings.name='Non-Color'; W,H=im.size
a=np.empty(W*H*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(H,W,4)[::-1,:,0].astype(np.float64)
PX=W/(math.pi*62); S0=105/360*math.pi*62
BL=[(1440,1930,315,790),(1130,2380,845,1040),(2590,3700,335,632),(2590,3560,650,832),(2590,3500,842,948),(2590,3210,955,1040),(4100,6760,400,745)]
B=np.vstack([np.load(blk),[tag]]); o=np.zeros_like(a); left=a.copy()
def cub(n_new,x):      # Catmull-Rom weights: rows of sample positions x over n samples
    i=np.floor(x).astype(int); t=x-i; w=np.stack([-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3]); return i,w
for (x0,x1,y0,y1),(sx,sz,ox,oz) in zip(BL,B):
    part=np.zeros_like(a); part[y0:y1,x0:x1]=a[y0:y1,x0:x1]; left[y0:y1,x0:x1]=0
    cs=((x0+x1)/2)/PX-S0; cz=34-((y0+y1)/2)/PX
    X=(((np.arange(W)+.5)/PX-S0-cs-ox)/sx+cs+S0)*PX-.5; Y=(34-(((34-(np.arange(H)+.5)/PX)-cz-oz)/sz+cz))*PX-.5
    r=np.zeros_like(a); i,w=cub(W,np.clip(X,2,W-4)); 
    for k in range(4): r+=part[:,i-1+k]*w[k]
    q=np.zeros_like(a); i,w=cub(H,np.clip(Y,2,H-4))
    for k in range(4): q+=r[i-1+k,:]*w[k][:,None]
    o=np.maximum(o,q)
print('left out of the blocks (must be 0):',round(float(left.max()),3))
o=np.clip(o,0,1); 
ys,xs=np.where(o>.5); print('ink box mm: s %.2f..%.2f  z %.2f..%.2f'%(xs.min()/PX-S0,xs.max()/PX-S0,34-ys.max()/PX,34-ys.min()/PX))
rgba=np.ones((H,W,4),np.float32); rgba[...,:3]=o[::-1,:,None]
n=bpy.data.images.new('l',W,H,alpha=False); n.colorspace_settings.name='Non-Color'; n.pixels.foreach_set(rgba.ravel()); n.filepath_raw=dst; n.file_format='PNG'; n.save()
