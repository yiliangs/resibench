import sys, json, math, zlib, struct
sys.path.insert(0,'/home/agent/work/tools')
from geom import *
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
L=json.load(open(sys.argv[1]))
f=L['facade']
inner=OUT.buffer(-f,join_style=2)
wpolys=[]
for w in L['walls']:
    t=w['thickness']; ls=LineString(w['path'])
    wpolys.append((ls.buffer(max(t,0.01)/2,cap_style=2,join_style=2),w))
cores=[(t,Polygon(p.exterior)) for t,p in core_polys()]
solid=unary_union([p for p,_ in wpolys]+[c for _,c in cores])
sp=inner.difference(solid)
spaces=list(sp.geoms) if hasattr(sp,'geoms') else [sp]
spaces=[s for s in spaces if s.area>0.05]
lab={}
problems=[]
for i,l in enumerate(L['labels']):
    p=Point(l['at']); hit=[k for k,s in enumerate(spaces) if s.contains(p)]
    if not hit: problems.append(('label not in space',l)); continue
    lab.setdefault(hit[0],[]).append(i)
unit_area={}; rooms={}
for k,s in enumerate(spaces):
    if k not in lab:
        if s.area>0.5: problems.append(('unlabelled space',round(s.area,2),[round(v,2) for v in rot(s.representative_point().coords[0])]))
        continue
    if len(lab[k])>1: problems.append(('multi labels',[L['labels'][i] for i in lab[k]]))
    l=L['labels'][lab[k][0]]
    u=l.get('unit','pub')
    unit_area[u]=unit_area.get(u,0)+s.area
    rooms.setdefault(u,[]).append((l['type'],round(s.area,2),k))
prog={p['unit_index']:p for p in D['programme']}
tot=0
for u in sorted(rooms,key=str):
    ua=unit_area[u]; tot+=ua if u!='pub' else 0
    tgt=prog[u]['net_area'] if u in prog else 0
    print(u, round(ua,1), tgt, f"{(ua/tgt-1)*100:+.1f}%" if tgt else '', sorted(rooms[u]))
print('total units', round(tot,1))
# doors
def space_at(pt):
    p=Point(pt)
    for k,s in enumerate(spaces):
        if s.distance(p)<1e-6 and s.contains(p): return k
    for t,c in cores:
        if c.contains(p): return 'core'
    return None
adj={}
for d in L['doors']:
    p=Point(d['at']); best=None
    for poly,w in wpolys:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        dd=ls.distance(p)
        if dd<=w['thickness']/2+0.02 and (best is None or dd<best[0]): best=(dd,w,ls)
    fac=OUT.exterior.distance(p)
    if best is None:
        problems.append(('door not in wall',d)); continue
    _,w,ls=best
    # direction of wall at nearest point
    s=ls.project(p); a=ls.interpolate(max(s-0.05,0)); b=ls.interpolate(min(s+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    q=ls.interpolate(s); off=w['thickness']/2+0.06
    sides=[]
    for sg in (1,-1):
        vals=set()
        for along in (-d['width']/2+0.08,0,d['width']/2-0.08):
            pt=(q.x+dx*along-dy*off*sg, q.y+dy*along+dx*off*sg)
            vals.add(space_at(pt))
        sides.append(vals)
    if any(len(v)!=1 for v in sides) or None in sides[0]|sides[1]:
        problems.append(('door sides unclear',d,[[ (L['labels'][lab[x][0]]['type'] if isinstance(x,int) and x in lab else x) for x in v] for v in sides]))
    a1=list(sides[0])[0]; b1=list(sides[1])[0]
    adj.setdefault(a1,set()).add(b1); adj.setdefault(b1,set()).add(a1)
    def nm(x): 
        if isinstance(x,int) and x in lab: l=L['labels'][lab[x][0]]; return (l['type'],l.get('unit'))
        return x
    d['_conn']=(nm(a1),nm(b1))
    if d['kind']=='entrance':
        if not ('core' in (a1,b1) or any(isinstance(x,int) and x in lab and 'unit' not in L['labels'][lab[x][0]] for x in (a1,b1))):
            problems.append(('entrance not to core/public',d['_conn']))
# zero walls adjacency: spaces touching via zero walls
for poly,w in wpolys:
    if w['thickness']>0: continue
    ls=LineString(w['path'])
    for k1,s1 in enumerate(spaces):
        if s1.distance(ls)<0.02:
            for k2,s2 in enumerate(spaces):
                if k2>k1 and s2.distance(ls)<0.02 and s1.distance(s2)<0.03:
                    inter=s1.buffer(0.02).intersection(s2.buffer(0.02))
                    if inter.area>0.02:
                        adj.setdefault(k1,set()).add(k2); adj.setdefault(k2,set()).add(k1)
# connectivity per unit
for u in rooms:
    if u=='pub': continue
    ks=[r[2] for r in rooms[u]]
    start=[k for k in ks if 'core' in adj.get(k,set())]
    if not start: problems.append(('unit has no entrance',u)); continue
    seen=set(start); st=list(start)
    while st:
        k=st.pop()
        for j in adj.get(k,()):
            if j in ks and j not in seen: seen.add(j); st.append(j)
    miss=[r[:2] for r in rooms[u] if r[2] not in seen]
    if miss: problems.append(('unreachable',u,miss))
    # cross-unit adjacency through doors
    for k in ks:
        for j in adj.get(k,()):
            if isinstance(j,int) and j in lab and L['labels'][lab[j][0]].get('unit')!=u and j not in ks:
                problems.append(('door between units',u,L['labels'][lab[j][0]]))
for p in problems: print('PROBLEM',p)
# render (rotated frame)
res=0.05
allpts=[rot(p) for p in D['outline']]
X0=min(p[0] for p in allpts)-0.5; Y0=min(p[1] for p in allpts)-0.5
X1=max(p[0] for p in allpts)+0.5; Y1=max(p[1] for p in allpts)+0.5
W=int((X1-X0)/res); H=int((Y1-Y0)/res)
xs=X0+(np.arange(W)+0.5)*res; ys=Y1-(np.arange(H)+0.5)*res
GX,GY=np.meshgrid(xs,ys)
OX=C*GX+S*GY; OY=-S*GX+C*GY
img=np.full((H,W,3),255,np.uint8)
from shapely import contains_xy
def fill(poly,col):
    m=contains_xy(poly,OX,OY); img[m]=col
fill(OUT,(40,40,40))
pal={'living':(250,220,150),'kitchen':(250,170,120),'dining':(240,200,120),'bedroom':(170,210,250),'bathroom':(150,240,230),'corridor':(220,220,220),'storeroom':(200,180,220),'balcony':(200,250,200)}
ucol={}
for k,s in enumerate(spaces):
    col=(255,0,255)
    if k in lab:
        l=L['labels'][lab[k][0]]; col=pal[l['type']]
        u=l.get('unit')
        if u is not None:
            t=(u*37)%60-30; col=tuple(int(max(0,min(255,c+t))) for c in col)
    fill(s,col)
for t,c in cores: fill(c,(120,120,120))
for d in L['doors']:
    fill(Point(d['at']).buffer(d['width']/2),(220,0,0) if d['kind']=='entrance' else (0,150,0))
for l in L['labels']:
    fill(Point(l['at']).buffer(0.12),(0,0,0))
def png(fn,a):
    h,w,_=a.shape
    raw=b''.join(b'\x00'+a[i].tobytes() for i in range(h))
    def ch(t,d): c=struct.pack('>I',len(d))+t+d; return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b''))
png(sys.argv[2] if len(sys.argv)>2 else 'render.png',img)
# also halves
png('render_s.png',img[H//2-20:,:]); png('render_n.png',img[:H//2+20,:])
print('--- facade contact')
for k,s in enumerate(spaces):
    if k in lab:
        l=L['labels'][lab[k][0]]
        if l['type'] in ('living','bedroom','kitchen'):
            inner_b=inner.exterior
            contact=s.buffer(0.02).intersection(OUT.buffer(-f+0.0001).exterior.buffer(0.03)).length/2 if False else s.exterior.intersection(inner.buffer(0.01).exterior.buffer(0.03)).length
            if contact<1.0: print(l, 'facade contact', round(contact,2))
