import json,sys
from inp import d
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
L=json.load(open('layout.json'))
out=Polygon(d['outline'])
free=out.buffer(-L['facade'],join_style=2)
cores=[]
for co in d['cores']:
    P=co['polygon']
    cores.append(Polygon(P['exterior'],P['holes']) if isinstance(P,dict) else Polygon(P))
    cores[-1]=Polygon(cores[-1].exterior)
wb=[]
for w in L['walls']:
    t=max(w['thickness'],0.01)
    wb.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
W=unary_union(wb)
sp=free.difference(W).difference(unary_union(cores))
polys=list(sp.geoms) if sp.geom_type=='MultiPolygon' else [sp]
polys=[p for p in polys if p.area>0.05]
lab={}
units={}
for i,l in enumerate(L['labels']):
    pt=Point(l['at']); hit=[j for j,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL MISS',l); continue
    j=hit[0]
    if j in lab: print('DOUBLE LABEL',l,lab[j])
    lab[j]=l
    units.setdefault(l.get('unit'),[]).append((l['type'],round(polys[j].area,1)))
for j,p in enumerate(polys):
    if j not in lab: print('unlabeled space area',round(p.area,2), [round(c,2) for c in p.centroid.coords[0]])
for u in sorted(units,key=lambda x:(x is None,x)):
    tot=sum(a for t,a in units[u])
    print(u, round(tot,1), units[u])
# doors: find the two spaces adjacent
for dd in L['doors']:
    pt=Point(dd['at'])
    near=[j for j,p in enumerate(polys) if p.distance(pt)<0.35]
    names=[(lab[j]['type'],lab[j].get('unit')) if j in lab else 'UNL' for j in near]
    if len(near)!=2: print('DOOR',dd,names)
    elif dd['kind']=='entrance' and not any(n!='UNL' and n[1] is None for n in names): print('ENTRANCE?',dd,names)

import numpy as np, zlib, struct, shapely
sc=25; X0,Y0=-1,-1; Wd=int(35*sc); Ht=int(40*sc)
xs=X0+np.arange(Wd)/sc; ys=Y0+(Ht-np.arange(Ht))/sc
XX,YY=np.meshgrid(xs,ys)
img=np.full((Ht,Wd,3),255,np.uint8)
img[shapely.contains_xy(out,XX,YY)]=(120,120,120)
pal=[(250,150,150),(150,230,150),(150,150,250),(240,230,120),(240,150,240),(140,230,230)]
for j,p in enumerate(polys):
    l=lab.get(j); c=(255,255,255) if l is None else (pal[l['unit']] if l.get('unit') is not None else (210,210,210))
    m=shapely.contains_xy(p,XX,YY)
    if l and l['type'] in('bathroom','corridor','storeroom'): c=tuple(int(v*0.8) for v in c)
    img[m]=c
for c in cores: img[shapely.contains_xy(c,XX,YY)]=(40,40,40)
for dd in L['doors']:
    x,y=dd['at']; i=int((Ht-(y-Y0)*sc)); k=int((x-X0)*sc)
    img[i-4:i+4,k-4:k+4]=(255,0,0) if dd['kind']=='entrance' else (0,0,0)
for l in L['labels']:
    x,y=l['at']; i=int((Ht-(y-Y0)*sc)); k=int((x-X0)*sc); img[i-2:i+2,k-2:k+2]=(0,0,255)
raw=b''.join(b'\x00'+img[r].tobytes() for r in range(Ht))
def ch(t,dat): return struct.pack('>I',len(dat))+t+dat+struct.pack('>I',zlib.crc32(t+dat)&0xffffffff)
open('plan.png','wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',Wd,Ht,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
