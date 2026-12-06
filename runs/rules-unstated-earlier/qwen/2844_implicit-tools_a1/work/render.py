import json, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString
import build as b

S=30
poly=b.poly
minx,miny,maxx,maxy=poly.bounds
W=int((maxx-minx)*S)+40; H=int((maxy-miny)*S)+40
def X(x): return (x-minx)*S+20
def Y(y): return H-((y-miny)*S+20)
img=np.full((H,W,3),245,dtype=np.uint8)

def fill(poly_xy, color):
    xs=[X(p[0]) for p in poly_xy]; ys=[Y(p[1]) for p in poly_xy]
    n=len(xs); ymin=max(0,int(min(ys))); ymax=min(H-1,int(max(ys)))
    for py in range(ymin,ymax+1):
        yc=py+0.5; xints=[]
        for i in range(n):
            j=(i+1)%n
            y1,y2=ys[i],ys[j]
            if (y1<=yc<y2) or (y2<=yc<y1):
                xints.append(xs[i]+(yc-y1)*(xs[j]-xs[i])/(y2-y1))
        xints.sort()
        for k in range(0,len(xints)-1,2):
            a=max(0,int(xints[k])); bb=min(W,int(xints[k+1])+1)
            if bb>a: img[py,a:bb]=color

ucol={0:(207,227,255),1:(216,242,208),2:(255,230,199),None:(233,233,233)}
fill(list(poly.exterior.coords),(247,247,247))
for i,r in enumerate(b.rooms):
    labs=b.assign.get(i,[]); un=labs[0]['unit'] if labs and 'unit' in labs[0] else None
    fill(list(r.exterior.coords), ucol.get(un,(255,221,221)))
fill(list(b.core.exterior.coords),(150,150,150))
for w in b.walls_xy:
    if w['thickness']>0:
        bd=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
        for g in (bd.geoms if hasattr(bd,'geoms') else [bd]):
            fill(list(g.exterior.coords),(30,30,30))
# doors
for d in b.doors_xy:
    cx,cy=X(d['at'][0]),Y(d['at'][1]); col=(200,0,0) if d['kind']=='entrance' else (0,100,200)
    for dy in range(-3,4):
        for dx in range(-3,4):
            if dx*dx+dy*dy<=9:
                px,py=int(cx+dx),int(cy+dy)
                if 0<=px<W and 0<=py<H: img[py,px]=col

def write_png(path,arr):
    Hh,Ww,_=arr.shape
    raw=b''.join(b'\x00'+arr[y].tobytes() for y in range(Hh))
    def chunk(typ,data):
        c=struct.pack('>I',len(data))+typ+data
        return c+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
    sig=b'\x89PNG\r\n\x1a\n'
    ihdr=struct.pack('>IIBBBBB',Ww,Hh,8,2,0,0,0)
    open(path,'wb').write(sig+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
write_png('/home/agent/work/plan.png',img)
print('wrote plan.png',W,H)
