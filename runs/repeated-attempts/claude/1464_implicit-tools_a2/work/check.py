import json, sys, zlib, struct
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import shapely, numpy as np
d=json.load(open('in.json')); L=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
outline=Polygon(d['outline']); F=L['facade']
inner=outline.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
wb=[]; zl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wb.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
solid=unary_union(wb+cores)
free=inner.difference(solid)
# split by zero lines
if zl:
    lines=unary_union([free.boundary]+zl)
    faces=[p for p in polygonize(lines) if free.contains(p.representative_point())]
else: faces=list(getattr(free,'geoms',[free]))
rooms=[]
for lb in L['labels']:
    pt=Point(lb['at'])
    f=[p for p in faces if p.contains(pt)]
    if not f: print('LABEL MISS',lb); rooms.append(None); continue
    rooms.append(f[0])
# duplicates
for i in range(len(rooms)):
    for j in range(i+1,len(rooms)):
        if rooms[i] is not None and rooms[i] is rooms[j]: print('DUP',L['labels'][i],L['labels'][j])
un=[p for p in faces if not any(p is r for r in rooms)]
print('unlabelled faces:',[round(p.area,2) for p in un if p.area>0.05])
units={}
for lb,r in zip(L['labels'],rooms):
    if r is None: continue
    u=lb.get('unit','pub'); units.setdefault(u,[]).append((lb['type'],round(r.area,1),r))
for u in sorted(units,key=str):
    net=sum(a for t,a,_ in units[u] if t!='balcony')
    tgt=d['programme'][u]['net_area'] if u!='pub' else 0
    print(u,'net',round(net,1),'target',tgt, [(t,a) for t,a,_ in units[u]])
# core adjacency
for i,r in enumerate(rooms):
    if r is None: continue
    for c,cp in zip(d['cores'],cores):
        if r.distance(cp)<0.02: print('CORE TOUCH',L['labels'][i]['type'],L['labels'][i].get('unit'),c['type'])
# doors
import collections
G=collections.defaultdict(set)
for dr in L['doors']:
    p=Point(dr['at'])
    # find wall
    best=None
    for w in L['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<max(w['thickness']/2,0.01)+1e-6: best=w;break
    if best is None: print('DOOR NOT IN WALL',dr); continue
    ls=LineString(best['path']); s=ls.project(p); 
    a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    tx,ty=b.x-a.x,b.y-a.y; n=(tx*tx+ty*ty)**.5; nx,ny=-ty/n,tx/n
    off=best['thickness']/2+0.08
    sides=[]
    for sg in (1,-1):
        q=Point(p.x+sg*nx*off,p.y+sg*ny*off)
        idx=[i for i,r in enumerate(rooms) if r is not None and r.contains(q)]
        if not idx:
            idx=['core%d'%k for k,cp in enumerate(cores) if cp.buffer(0.1).contains(q)] or ['?']
        sides.append(idx[0])
    if '?' in sides: print('DOOR side unknown',dr,sides)
    G[sides[0]].add(sides[1]); G[sides[1]].add(sides[0])
    # check door width fits along the wall segment within both rooms
    for sd in sides:
        if isinstance(sd,int):
            seg=LineString([(p.x-tx/n*dr['width']/2+sg*0,p.y-ty/n*dr['width']/2),(p.x+tx/n*dr['width']/2,p.y+ty/n*dr['width']/2)])
            for sg in (1,-1):
                sh=shapely.affinity.translate(seg,sg*nx*off,sg*ny*off)
                if rooms[sd].contains(sh): break
            else: print('door too wide for',L['labels'][sd]['type'],L['labels'][sd].get('unit'),dr)
for i in range(len(rooms)):
    for j in range(i+1,len(rooms)):
        a,b=L['labels'][i],L['labels'][j]
        if rooms[i] is None or rooms[j] is None or a.get('unit')!=b.get('unit'): continue
        if rooms[i].boundary.intersection(rooms[j].boundary).length>0.5: G[i].add(j); G[j].add(i); print('open',a['type'],b['type'],a.get('unit'))
# reachability from cores
seen=set(); st=[k for k in G if isinstance(k,str)]
while st:
    k=st.pop()
    if k in seen: continue
    seen.add(k); st+=list(G[k])
for i,r in enumerate(rooms):
    if r is not None and i not in seen: print('UNREACHABLE',L['labels'][i])
# render
minx,miny,maxx,maxy=outline.bounds; S=14
Wd=int((maxx-minx)*S)+1; Hd=int((maxy-miny)*S)+1
xs=np.linspace(minx,maxx,Wd); ys=np.linspace(maxy,miny,Hd)
XX,YY=np.meshgrid(xs,ys)
img=np.full((Hd,Wd,3),255,np.uint8)
pal={'living':(250,200,120),'kitchen':(240,120,90),'bedroom':(120,170,240),'bathroom':(120,220,220),'corridor':(200,200,200),'storeroom':(170,140,110),'balcony':(160,230,140),'dining':(240,180,200)}
img[shapely.contains_xy(outline,XX,YY)]=(60,60,60)
for lb,r in zip(L['labels'],rooms):
    if r is None: continue
    c=np.array(pal[lb['type']]); 
    if 'unit' in lb: c=(c*(0.75+0.05*lb['unit'])).clip(0,255)
    img[shapely.contains_xy(r,XX,YY)]=c
for cp in cores: img[shapely.contains_xy(cp,XX,YY)]=(255,0,255)
for dr in L['doors']:
    img[shapely.contains_xy(Point(dr['at']).buffer(dr['width']/2),XX,YY)&~shapely.contains_xy(unary_union([r for r in rooms if r is not None]),XX,YY)]=(255,255,0)
raw=b''.join(b'\x00'+img[i].tobytes() for i in range(Hd))
def ch(t,b): return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
open('plan.png','wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',Wd,Hd,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
