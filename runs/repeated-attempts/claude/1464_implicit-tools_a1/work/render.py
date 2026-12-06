import pickle, zlib, struct, numpy as np
from shapely.geometry import Point
from shapely import contains_xy
outl,inner,cores,solids,polys,labels,doors=pickle.load(open('state.pkl','rb'))
from shapely.ops import unary_union
S=20 # px per m
minx,miny,maxx,maxy=outl.bounds
Wp=int((maxx-minx)*S)+4; Hp=int((maxy-miny)*S)+4
xs=minx+(np.arange(Wp)+0.5)/S; ys=maxy-(np.arange(Hp)+0.5)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((Hp,Wp,3),255,np.uint8)
cols={'living':(255,220,150),'kitchen':(255,160,120),'bedroom':(170,210,255),'bathroom':(150,240,240),'corridor':(220,220,220),'storeroom':(200,180,140),'balcony':(190,240,170)}
for (p,typ,u) in labels:
    for q in polys:
        if q.contains(Point(p)):
            m=contains_xy(q,X,Y); img[m]=cols[typ]
m=contains_xy(outl,X,Y)&~contains_xy(inner,X,Y); img[m]=(60,60,60)
for s in solids:
    img[contains_xy(s,X,Y)]=(0,0,0)
for c in cores: img[contains_xy(c,X,Y)]=(255,0,255)
for (p,w,k) in doors:
    img[contains_xy(Point(p).buffer(w/2),X,Y)&~contains_xy(unary_union(cores),X,Y)]=(255,0,0) if k=='entrance' else (0,160,0)
def png(a,fn):
    h,w,_=a.shape
    raw=b''.join(b'\x00'+a[i].tobytes() for i in range(h))
    def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png(img,'plan.png')
