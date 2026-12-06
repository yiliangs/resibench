import json,sys,math,zlib,struct
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from rot import D,R
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
O=Polygon(D['outline'])
F=L['facade']
inner=O.buffer(-F,join_style=2)
cores=[]
for k in D['cores']:
    P=k['polygon']; cores.append(Polygon(P if isinstance(P,list) else P['exterior'],None if isinstance(P,list) else P['holes']))
CU=unary_union(cores)
wg=[]
for wl in L['walls']:
    p=wl['path']; t=wl['thickness']
    ls=LineString(p)
    if t==0: wg.append(ls.buffer(0.005,cap_style=2,join_style=2))
    else: wg.append(ls.buffer(t/2,cap_style=2,join_style=2,mitre_limit=10))
WU=unary_union(wg)
free=inner.difference(WU).difference(CU)
comps=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
# overlap of walls with cores
ov=WU.intersection(CU).area
print('wall/core overlap area %.3f'%ov)
lab_of={}
for i,l in enumerate(L['labels']):
    pt=Point(l['at']); hit=[j for j,c in enumerate(comps) if c.contains(pt)]
    if not hit: print('LABEL NOT IN SPACE',l); continue
    lab_of.setdefault(hit[0],[]).append(i)
units={}
for j,c in enumerate(comps):
    ls=lab_of.get(j,[])
    if len(ls)>1: print('MULTI LABEL comp',[L['labels'][i] for i in ls],round(c.area,2))
    if not ls:
        if c.area>0.05: print('unlabeled %.2f at'%c.area,[round(x,2) for x in R(c.representative_point().coords[0])])
        continue
    l=L['labels'][ls[0]]
    u=l.get('unit','pub'); units.setdefault(u,[]).append((l['type'],round(c.area,2),c))
for u in sorted(units,key=str):
    rs=units[u]; net=sum(a for t,a,_ in rs if t!='balcony')
    tgt=[p['net_area'] for p in D['programme'] if p['unit_index']==u]
    print('UNIT',u,'net %.1f target'%net,tgt)
    for t,a,c in rs:
        b=c.minimum_rotated_rectangle; xs=list(b.exterior.coords)
        d1=math.dist(xs[0],xs[1]); d2=math.dist(xs[1],xs[2])
        print('   %-10s %6.2f  bbox %.2fx%.2f'%(t,a,d1,d2), 'touchCore' if c.buffer(0.02).intersects(CU) else '', 'facade' if c.buffer(0.05).intersects(O.exterior.buffer(F+0.01)) else '')
# doors
compsP=comps
def which(pt):
    for j,c in enumerate(comps):
        if c.buffer(0.01).contains(pt): return j
    return None
for d in L['doors']:
    pt=Point(d['at'])
    best=None
    for wl,g in zip(L['walls'],wg):
        if g.buffer(0.01).contains(pt): best=wl;break
    if best is None: print('DOOR NOT IN WALL',d); continue
    p=best['path']; t=best['thickness']
    # find segment
    ls=LineString(p); s=ls.project(pt); a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(min(ls.length,s+0.01))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=t/2+0.08
    s1=which(Point(pt.x+nx*off,pt.y+ny*off)); s2=which(Point(pt.x-nx*off,pt.y-ny*off))
    def nm(j):
        if j is None:
            q1=Point(pt.x+nx*off,pt.y+ny*off); q2=Point(pt.x-nx*off,pt.y-ny*off)
            return 'NONE'
        ls_=lab_of.get(j,[]); 
        if not ls_: return 'unlab'
        l=L['labels'][ls_[0]]; return '%s/%s'%(l['type'],l.get('unit','P'))
    # also check sides near core
    c1=CU.contains(Point(pt.x+nx*off,pt.y+ny*off)); c2=CU.contains(Point(pt.x-nx*off,pt.y-ny*off))
    print('door',d['kind'],[round(x,2) for x in R(d['at'])],nm(s1),'core' if c1 else '', '|',nm(s2),'core' if c2 else '')
# render
Wd,Hd=700,1400; S=40
img=[[ (255,255,255) for _ in range(Wd)] for _ in range(Hd)]
from shapely.prepared import prep
import random
cols={}
random.seed(1)
items=[(CU,(60,60,60)),(WU.intersection(O),(0,0,0)),(O.difference(inner),(120,120,120))]
for j,c in enumerate(comps):
    ls=lab_of.get(j)
    if ls:
        l=L['labels'][ls[0]]; t=l['type']
        base={'living':(250,220,150),'kitchen':(250,170,120),'bedroom':(170,210,250),'bathroom':(150,240,240),'corridor':(220,220,220),'storeroom':(200,180,230),'balcony':(190,240,170)}[t]
        if 'unit' not in l: base=(255,120,120)
        u=l.get('unit',0); k=[0,15,-15,30][u] if 'unit' in l else 0
        base=tuple(max(0,min(255,x-k)) for x in base)
    else: base=(255,0,255)
    items.insert(0,(c,base))
pre=[(prep(g),col) for g,col in items]
from rot import INV
for py in range(Hd):
    v=(Hd-py)/S -0.5
    for px in range(Wd):
        u=px/S-0.5
        x,y=INV((u,v)); p=Point(x,y)
        for g,col in reversed(pre):
            if g.contains(p): img[py][px]=col;break
for d in L['doors']:
    u,v=R(d['at']); px=int((u+0.5)*S); py=int(Hd-(v+0.5)*S)
    for a in range(-3,4):
        for b in range(-3,4):
            if 0<=py+a<Hd and 0<=px+b<Wd: img[py+a][px+b]=(0,160,0) if d['kind']=='room' else (255,0,0)
raw=b''.join(b'\x00'+bytes([c for px in row for c in px]) for row in img)
def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',Wd,Hd,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
open('plan.png','wb').write(png)
