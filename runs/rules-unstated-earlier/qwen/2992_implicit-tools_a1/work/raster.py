import json, zlib, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline']); CORES=[Polygon(c['polygon']) for c in D['cores']]
inner = OUT.buffer(-L['facade'], join_style=2)
wb = unary_union([LineString(w['path']).buffer(max(w['thickness'],0.001)/2,cap_style=2,join_style=2) for w in L['walls']])
free = inner.difference(wb).difference(unary_union(CORES))
polys = sorted([p for p in (free.geoms if hasattr(free,'geoms') else [free]) if p.area>0.02], key=lambda p:-p.area)
S=26.0; Wd,Ht=1000,660
img=np.full((Ht,Wd,3),255,np.uint8)
xs=np.arange(Wd); ys=np.arange(Ht)
X,Y=np.meshgrid(xs,ys)
PX=(X-20)/S; PY=(640-Y)/S
COL={'living':(255,233,176),'bedroom':(207,228,255),'kitchen':(255,214,214),'bathroom':(214,240,232),
     'corridor':(238,238,238),'storeroom':(230,220,240),'balcony':(232,245,208)}
def paint(geom, col):
    if geom.is_empty: return
    minx,miny,maxx,maxy=geom.bounds
    x0=max(0,int((minx*S+20))-2); x1=min(Wd,int(maxx*S+20)+3)
    y0=max(0,int(640-maxy*S)-2); y1=min(Ht,int(640-miny*S)+3)
    if x1<=x0 or y1<=y0: return
    px=PX[y0:y1,x0:x1].ravel(); py=PY[y0:y1,x0:x1].ravel()
    m=shapely.contains_xy(geom,px,py).reshape(y1-y0,x1-x0)
    img[y0:y1,x0:x1][m]=col
paint(OUT,(247,247,247))
paint(OUT.difference(inner),(150,150,150))
for p in polys:
    lab=[l for l in L['labels'] if p.contains(Point(l['at']))]
    t=lab[0]['type'] if lab else 'living'
    paint(p,COL.get(t,(255,255,255)))
paint(wb,(60,60,60))
for c in CORES: paint(c,(176,58,46))
for dr in L['doors']:
    x,y=dr['at']; cx=int(x*S+20); cy=int(640-y*S)
    img[max(0,cy-3):cy+4, max(0,cx-3):cx+4]=(31,122,31)
def chunk(t,d):
    c=struct.pack('>I',len(d))+t+d
    return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
raw=b''.join(b'\x00'+img[r].tobytes() for r in range(Ht))
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',Wd,Ht,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b'')
open('/home/agent/work/plan.png','wb').write(png)
print('png written')
