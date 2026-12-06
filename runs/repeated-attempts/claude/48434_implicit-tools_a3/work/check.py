import sys,math,zlib,struct,json
import numpy as np
exec(open('build.py').read())
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
import shapely
inner=O.buffer(-F,join_style=2)
band=O.difference(inner)
coreU=unary_union([g for _,g in coresL])
wallg=[LineString(p).buffer(th/2,cap_style=2,join_style=2) for p,th in W if th>0]
free=inner.difference(coreU).difference(unary_union(wallg))
zl=[LineString(p) for p,th in W if th==0]
# split free by zero lines
lines=unary_union([free.boundary]+zl)
polys=[p for p in polygonize(lines) if free.buffer(1e-6).contains(p.representative_point()) and free.contains(p.representative_point())]
polys=[p for p in polys if p.area>1e-4]
rooms={}
unl=[]
for i,p in enumerate(polys):
    ls=[l for l in L if p.contains(Point(l[0]))]
    if len(ls)!=1:
        unl.append((i,len(ls),round(p.area,2),[round(c,2) for c in p.centroid.coords[0]]))
    for l in ls: rooms.setdefault(i,[]).append(l)
print('unlabeled/multi:',unl)
for l in L:
    if not any(p.contains(Point(l[0])) for p in polys): print('label in no room',l)
area={}
for i,ls in rooms.items():
    l=ls[0]; a=polys[i].area
    print(l[1],l[2],round(a,2), 'minw=%.2f'%(2*max(0.0,1e-9)))
    if l[2] is not None: area[l[2]]=area.get(l[2],0)+a
    else: area['pub']=area.get('pub',0)+a
print({k:round(v,1) for k,v in area.items()})
# doors: check each door is in a wall and connects two rooms
def roomat(pt):
    for i,p in enumerate(polys):
        if p.buffer(0.02).contains(Point(pt)): return i
    return None
for p,wd,k in D:
    # find wall containing
    best=None
    for (path,th) in W:
        ls=LineString(path)
        if ls.distance(Point(p))<1e-3 and th>0:
            # direction
            seg=None
            for a,b in zip(path[:-1],path[1:]):
                if LineString([a,b]).distance(Point(p))<1e-3: seg=(a,b)
            dx,dy=seg[1][0]-seg[0][0],seg[1][1]-seg[0][1]; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
            off=th/2+0.05
            r1=roomat((p[0]+nx*off,p[1]+ny*off)); r2=roomat((p[0]-nx*off,p[1]-ny*off))
            # check opening extents within both rooms
            ux,uy=dx/n,dy/n
            ok=True
            for s in (-wd/2,wd/2):
                for sg in (1,-1):
                    q=(p[0]+ux*s+sg*nx*off,p[1]+uy*s+sg*ny*off)
                    if roomat(q)!=(r1 if sg==1 else r2): ok=False
            best=(r1,r2,ok)
    if best is None: print('DOOR NOT IN WALL',p); continue
    r1,r2,ok=best
    n1=rooms.get(r1,[(None,'?',None)])[0][1:] if r1 is not None else None
    n2=rooms.get(r2,[(None,'?',None)])[0][1:] if r2 is not None else None
    if not ok or r1 is None or r2 is None: print('door issue',p,n1,n2,ok)
# connectivity per unit
import collections
adj=collections.defaultdict(set)
for p,wd,k in D:
    pass
# render
S=25
minx,miny,maxx,maxy=O.bounds
Wd=int((maxx-minx)*S)+20; Ht=int((maxy-miny)*S)+20
xs=minx-10/S+np.arange(Wd)/S; ys=maxy+10/S-np.arange(Ht)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((Ht,Wd,3),255,np.uint8)
col={'living':(250,220,150),'kitchen':(250,170,120),'bedroom':(170,210,250),'bathroom':(150,240,230),'corridor':(220,220,220),'storeroom':(200,180,240),None:(255,0,255)}
ucol={0:(1,0.85,0.85),1:(0.85,1,0.85),2:(0.85,0.85,1),3:(1,1,0.8),None:(1,1,1)}
for i,p in enumerate(polys):
    m=shapely.contains_xy(p,X,Y)
    if i in rooms:
        ty,u=rooms[i][0][1],rooms[i][0][2]
        c=np.array(col[ty])*np.array(ucol[u])
    else: c=(255,0,255)
    img[m]=c
for _,g in coresL: img[shapely.contains_xy(g,X,Y)]=(90,90,90)
for p,wd,k in D:
    m=shapely.contains_xy(Point(p).buffer(wd/2),X,Y)&~shapely.contains_xy(free,X,Y)
    img[m]=(255,0,0) if k=='entrance' else (0,160,0)
for l in L:
    m=shapely.contains_xy(Point(l[0]).buffer(0.12),X,Y); img[m]=(0,0,0)
def png(fn,a):
    h,w_,_=a.shape
    raw=b''.join(b'\x00'+a[r].tobytes() for r in range(h))
    def ch(t,dd): c=struct.pack('>I',len(dd))+t+dd; return c+struct.pack('>I',zlib.crc32(t+dd)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w_,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png('plan.png',img)

for i,p in enumerate(polys):
    for ty,g in coresL:
        if p.distance(g)<0.02 and (rooms.get(i,[(0,0,'x')])[0][2] is not None): print('room touches core',rooms.get(i),ty)
# connectivity
G=collections.defaultdict(set)
def link(a,b): G[a].add(b); G[b].add(a)
for p,wd,k in D:
    for (path,th) in W:
        if th>0 and LineString(path).distance(Point(p))<1e-3:
            for a,b in zip(path[:-1],path[1:]):
                if LineString([a,b]).distance(Point(p))<1e-3:
                    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n; off=th/2+0.05
                    link(roomat((p[0]+nx*off,p[1]+ny*off)),roomat((p[0]-nx*off,p[1]-ny*off)))
for z in zl:
    ts=[i for i,p in enumerate(polys) if p.buffer(0.01).intersection(z).length>0.3]
    for a in ts:
        for b in ts:
            if a!=b and polys[a].buffer(0.01).intersection(polys[b].buffer(0.01)).length>0 or (a!=b and polys[a].buffer(0.02).intersects(polys[b])): link(a,b)
pub=[i for i in rooms if rooms[i][0][2] is None]
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in G[x]:
        if y not in seen: seen.add(y); st.append(y)
for i in rooms:
    if i not in seen: print('UNREACHABLE',rooms[i])
for i in rooms:
    u=rooms[i][0][2]
    for j in G[i]:
        if j in rooms and rooms[j][0][2] is not None and u is not None and rooms[j][0][2]!=u: print('cross-unit link',rooms[i],rooms[j])
print('conn ok')
