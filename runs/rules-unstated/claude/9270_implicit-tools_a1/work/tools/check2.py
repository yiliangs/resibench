import json,sys
sys.path.insert(0,'/home/agent/work')
from inp import outline,cores
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, nearest_points
L=json.load(open('/home/agent/work/layout.json'))
O=Polygon(outline); f=L['facade']
band=O.difference(O.buffer(-f,join_style=2))
ws=[(w,LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2)) for w in L['walls']]
C=[Polygon(c['polygon']) for c in cores]
free=O.difference(unary_union([band]+[g for _,g in ws]+C))
polys=list(free.geoms)
lab={}
for lb in L['labels']:
    i=[k for k,p in enumerate(polys) if p.contains(Point(lb['at']))][0]; lab[i]=(lb['type'],lb.get('unit','pub'))
def which(pt):
    for k,p in enumerate(polys):
        if p.buffer(0.02).contains(pt): return lab.get(k)
import math
for d in L['doors']:
    pt=Point(d['at'])
    cand=[(w,g) for w,g in ws if g.buffer(0.01).contains(pt) and w['thickness']>0]
    if not cand: print('DOOR NOT IN WALL',d); continue
    w,g=cand[0]; ls=LineString(w['path'])
    s=ls.project(pt); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    t=w['thickness']/2+0.05
    s1=which(Point(pt.x+nx*t,pt.y+ny*t)); s2=which(Point(pt.x-nx*t,pt.y-ny*t))
    # check width fits: endpoints of door along wall
    e1=Point(pt.x+dx/n*d['width']/2,pt.y+dy/n*d['width']/2); e2=Point(pt.x-dx/n*d['width']/2,pt.y-dy/n*d['width']/2)
    ok=all(which(Point(e.x+nx*t*s,e.y+ny*t*s))==(s1 if s>0 else s2) for e in (e1,e2) for s in (1,-1))
    print(d['kind'],d['width'],s1,s2,'' if ok else 'WIDTH-OVERFLOW')
# adjacency: unit rooms touching cores or other units' rooms
for k,p in enumerate(polys):
    if k not in lab: continue
    u=lab[k][1]
    for c in C:
        if u!='pub' and p.distance(c)<0.02: print('TOUCH CORE',lab[k])
    for j,q in enumerate(polys):
        if j>k and j in lab and lab[j][1]!=u and p.distance(q)<0.02: print('TOUCH',lab[k],lab[j])
