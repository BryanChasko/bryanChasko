"""neutral white for buddy's chest, belly, paws; inner ear stays pink.
python3 buddy_white.py <sdxl render png> <out png>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)/255
H,W,_=a.shape; s=W/960
mx=a.max(2); mn=a.min(2); sat=(mx-mn)/np.maximum(mx,1e-3)
box=np.zeros((H,W),bool); box[int(165*s):int(525*s), int(285*s):int(575*s)]=True
box[int(160*s):int(240*s), int(465*s):int(555*s)]=False  # inner ear
m=box&(mn>0.5)&(sat<0.4)&(a[...,2]>=a[...,1]-0.02)
m=ndimage.binary_opening(m,iterations=1)
lab,n=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,n+1))
keep=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>400])
soft=ndimage.gaussian_filter(keep.astype(np.float32),1.5)
lum=0.3*a[...,0]+0.59*a[...,1]+0.11*a[...,2]
white=np.clip(np.stack([lum*0.99,lum,lum*1.03],2)*1.04,0,1)
out=a*(1-soft[...,None])+white*soft[...,None]
Image.fromarray((out*255).astype(np.uint8)).save(sys.argv[2])
