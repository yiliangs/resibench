import json, zlib, struct, numpy as np
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import shapely
lay=json.load(open('layout.json'))
out=Polygon(O); F=lay['facade']
inner=out.buffer(-F,join_style=2)
band=out.difference(inner)
ws=[]
for w in lay['walls']:
    if w['thickness']>0:
        ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
wallU=unary_union(ws)
cores=unary_union([Polygon(v) for v in C.values()])
# zero walls: split
zl=[LineString(w['path']) for w in lay['walls'] if w['thickness']==0]
free=inner.difference(wallU).difference(cores)
# split by zero lines
if zl:
    from shapely.ops import split
    geoms=list(getattr(free,'geoms',[free]))
    for z in zl:
        ng=[]
        for g in geoms:
            ng+= list(split(g,z).geoms)
        geoms=ng
else: geoms=list(getattr(free,'geoms',[free]))
geoms=[g for g in geoms if g.area>0.01]
units={}
used=set(); res=[]
for l in lay['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(geoms) if g.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP LABEL',l)
    used.add(i)
    u=l.get('unit','pub'); units.setdefault(u,[]).append((l['type'],round(geoms[i].area,2)))
    res.append((i,l))
for u,v in units.items():
    tot=sum(a for t,a in v if t!='balcony')
    print(u,round(tot,1),v)
for i,g in enumerate(geoms):
    if i not in used: print('UNLABELED',round(g.area,2),[round(a,2) for a in toL(g.representative_point().coords[0])])
# doors: which spaces they connect
lab_of={i:l for i,l in res}
for d in lay['doors']:
    p=Point(d['at'])
    # find wall containing
    near=[g for g in geoms if g.distance(p)<0.3]
    ids=[i for i,g in enumerate(geoms) if g.distance(p)<0.25]
    desc=[(lab_of[i]['type'],lab_of[i].get('unit')) if i in lab_of else 'CORE/none' for i in ids]
    if cores.distance(p)<0.3: desc.append('CORE')
    print('door',d['kind'],[round(a,2) for a in toL(d['at'])],desc)
# render
S=25
minx,miny,maxx,maxy=out.bounds
W_=int((maxx-minx)*S)+2;H_=int((maxy-miny)*S)+2
xs=minx+(np.arange(W_)+.5)/S; ys=maxy-(np.arange(H_)+.5)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((H_,W_,3),255,np.uint8)
cols={'living':(250,200,120),'kitchen':(250,150,80),'bedroom':(150,200,250),'bathroom':(120,230,230),'corridor':(220,220,220),'storeroom':(180,160,140),'balcony':(170,240,150)}
for i,l in res:
    m=shapely.contains_xy(geoms[i],X,Y)
    c=np.array(cols[l['type']]); 
    if 'unit' not in l: c=np.array((255,100,255))
    else: c=(c*(0.7+0.1*l['unit'])).clip(0,255)
    img[m]=c
for g,c in [(band,(60,60,60)),(wallU,(0,0,0)),(cores,(255,0,0))]:
    img[shapely.contains_xy(g,X,Y)]=c
for d in lay['doors']:
    m=(X-d['at'][0])**2+(Y-d['at'][1])**2<(d['width']/2)**2
    img[m & shapely.contains_xy(wallU.union(band),X,Y)]=(0,200,0)
def png(a,fn):
    h,w,_=a.shape
    raw=b''.join(b'\x00'+a[r].tobytes() for r in range(h))
    def ch(t,d): c=struct.pack('>I',len(d))+t+d; return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png(img,'plan.png')
