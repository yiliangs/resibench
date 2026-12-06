import json,zlib,struct
import numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely import contains_xy
from shapely.affinity import affine_transform
from geo import *
o=json.load(open('layout.json'))
# transform global->local shapely
def toLocal(g):
    # L(p) = (p.v+OX, p.u+OY)
    return affine_transform(g,[vx,vy,ux,uy,OX,OY])
outl=toLocal(Polygon(d['outline']))
inner=outl.buffer(-o['facade'],join_style=2)
cores=[toLocal(Polygon(c['polygon'])) for c in d['cores']]
wg=[toLocal(LineString(w['path'])).buffer(max(w['thickness']/2,0.002),cap_style=2,join_style=2) for w in o['walls']]
free=inner.difference(unary_union(wg+cores))
parts=list(free.geoms)
S=25
Wd,Ht=int(14*S),int(41*S)
xs=(np.arange(Wd)+0.5)/S; ys=(np.arange(Ht)+0.5)/S
X,Y=np.meshgrid(xs,ys[::-1])
img=np.zeros((Ht,Wd,3),np.uint8); img[:]=(40,40,40)
img[contains_xy(outl,X,Y)]=(120,120,120)
col={0:(230,180,180),1:(180,230,180),2:(180,180,230),3:(230,230,160),'pub':(255,255,255)}
tcol={'bathroom':-60,'corridor':30,'storeroom':-90,'kitchen':-30,'living':15,'bedroom':0}
for lb in o['labels']:
    p=toLocal(Point(lb['at']))
    for g in parts:
        if g.contains(p):
            c=np.array(col[lb.get('unit','pub')])+tcol.get(lb['type'],0)
            img[contains_xy(g,X,Y)]=np.clip(c,0,255)
for c in cores: img[contains_xy(c,X,Y)]=(200,60,60)
for dr in o['doors']:
    p=toLocal(Point(dr['at']))
    img[contains_xy(p.buffer(dr['width']/2),X,Y)&~contains_xy(free,X,Y)]=(0,150,255)
raw=b''.join(b'\x00'+img[i].tobytes() for i in range(Ht))
def chunk(t,data): return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',Wd,Ht,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
open('plan.png','wb').write(png)
