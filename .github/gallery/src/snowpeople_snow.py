import numpy as np, math, random
from PIL import Image, ImageFilter
from scipy import ndimage
import sys
src=Image.open(sys.argv[1]).convert("RGB")
W,H=800,457
base=np.asarray(src.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
lum=base.max(axis=2)
# lights: bright, saturated-ish spots, away from the cat (cat sits left-center low)
mask=(lum>0.7)&((base.max(axis=2)-base.min(axis=2))>0.3)
lab,n=ndimage.label(mask)
sizes=ndimage.sum(mask,lab,range(1,n+1))
rng=np.random.default_rng(7)
keep=[i+1 for i,s in enumerate(sizes) if 6<s<4000]
phase={k:rng.uniform(0,2*math.pi) for k in keep}
speed={k:rng.choice([1,2]) for k in keep}
glowmask={}
lightmap=np.zeros((H,W,len(keep)),np.float32) if False else None
blobs=[]
sl=ndimage.find_objects(lab)
for k in keep:
    ys,xs=sl[k-1]; y0,y1=max(ys.start-8,0),min(ys.stop+8,H); x0,x1=max(xs.start-8,0),min(xs.stop+8,W)
    m=(lab[y0:y1,x0:x1]==k).astype(np.float32); m=ndimage.gaussian_filter(m,3)
    blobs.append((k,(y0,y1,x0,x1),m/m.max()))
print("lights",len(blobs))
N=48
# rain layer: streaks
drops=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(14,30),rng.uniform(0.15,0.45)) for _ in range(260)]
frames=[]
for f in range(N):
    t=f/N
    img=base.copy()
    for k,(y0,y1,x0,x1),m in blobs:
        a=0.5+0.5*math.sin(2*math.pi*(t*speed[k])+phase[k])
        g=(0.82+0.3*a)
        img[y0:y1,x0:x1]*=(1+(g-1)*m[...,None])
    rain=Image.new("L",(W,H),0)
    from PIL import ImageDraw
    d=ImageDraw.Draw(rain)
    for x,y,l,al in drops:
        r_=l/14
        yy=(y+t*H)%(H+20)-10; xx=(x+6*math.sin(2*math.pi*t+y))%W
        d.ellipse([xx-r_,yy-r_,xx+r_,yy+r_],fill=int(255*al*1.6))
    r=np.asarray(rain.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)/255
    img=img*(1-r[...,None]*0.6)+r[...,None]*np.array([0.95,0.97,1.0])*0.6
    # slow sheen
    img*=1+0.02*math.sin(2*math.pi*t)
    frames.append(Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)))
frames[0].save("snowpeople-snow.webp",save_all=True,append_images=frames[1:],duration=90,loop=0,quality=78,method=6)
frames[10].save('sp_check.png')
