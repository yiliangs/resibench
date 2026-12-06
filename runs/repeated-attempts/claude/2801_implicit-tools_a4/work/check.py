import json, zlib, struct, sys
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from inp import D
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
F=L['facade']
out=Polygon(D['outline'])
inner=out.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in D['cores']]
solids=[out.difference(inner)]+cores
for w in L['walls']:
    if w['thickness']>0:
        solids.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
solid=unary_union(solids)
free=out.difference(solid)
# zero walls split
zl=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
faces=[]
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
for g in geoms:
    if zl:
        from shapely.ops import split
        parts=[g]
        for z in zl:
            np_=[]
            for p in parts:
                r=split(p,z); np_+=list(r.geoms)
            parts=np_
        faces+=parts
    else: faces.append(g)
area={}; used=set(); tot={}
for lab in L['labels']:
    pt=Point(lab['at']); hit=None
    for i,f in enumerate(faces):
        if f.contains(pt): hit=i
    key=(lab.get('unit'),lab['type'])
    if hit is None: print('LABEL MISS',lab); continue
    if hit in used: print('DUP face',lab)
    used.add(hit)
    a=faces[hit].area
    print(f"u{lab.get('unit')} {lab['type']:10s} {a:6.1f}  bbox {[round(x,1) for x in faces[hit].bounds]}")
    tot[lab.get('unit')]=tot.get(lab.get('unit'),0)+a
for i,f in enumerate(faces):
    if i not in used and f.area>0.05: print('unlabeled face',round(f.area,2),f.representative_point())
print({k:round(v,1) for k,v in tot.items()})
# doors: check in some wall
for d in L['doors']:
    p=Point(d['at']); best=min(((LineString(w['path']).distance(p),w['thickness']) for w in L['walls'] if w['thickness']>0))
    if best[0]>0.02: print('door off wall',d,best)
# render
S=25
minx,miny,maxx,maxy=out.bounds
Wd=int((maxx+1)*S); H=int((maxy+1)*S)
xs=(np.arange(Wd)+.5)/S; ys=maxy+0.5-(np.arange(H)+.5)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((H,Wd,3),255,np.uint8)
pal=[(230,180,180),(180,230,180),(180,180,230),(230,230,160),(200,200,200)]
tcol={'living':0,'kitchen':40,'bedroom':80,'bathroom':-60,'corridor':-30,'storeroom':-90}
for lab in L['labels']:
    pt=Point(lab['at'])
    for f in faces:
        if f.contains(pt):
            u=lab.get('unit'); c=np.array(pal[4 if u is None else u],int)+tcol.get(lab['type'],0)
            m=shapely.contains_xy(f,X,Y); img[m]=np.clip(c,0,255)
m=shapely.contains_xy(solid,X,Y); img[m]=(40,40,40)
for c in cores:
    m=shapely.contains_xy(c,X,Y); img[m]=(200,0,0)
for d in L['doors']:
    m=(X-d['at'][0])**2+(Y-d['at'][1])**2<(d['width']/2)**2
    img[m]=(0,160,255) if d['kind']=='entrance' else (255,140,0)
for lab in L['labels']:
    m=(X-lab['at'][0])**2+(Y-lab['at'][1])**2<0.01
    img[m]=(0,0,0)
raw=b''.join(b'\x00'+img[r].tobytes() for r in range(H))
def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
open('plan.png','wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',Wd,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
print('--- core contacts')
for lab in L['labels']:
    pt=Point(lab['at'])
    for f in faces:
        if f.contains(pt):
            for c,cd in zip(cores,D['cores']):
                d=f.distance(c)
                if d<0.05: print(lab.get('unit'),lab['type'],cd['type'],round(d,3))
