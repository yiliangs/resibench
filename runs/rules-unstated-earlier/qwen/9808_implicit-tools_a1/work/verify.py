import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from collections import defaultdict

D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(D['outline'])
FAC=L['facade']
facband=OUT.difference(OUT.buffer(-FAC))
cores=[]
for c in D['cores']:
    p=c['polygon']; cores.append(Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p))
coreU=unary_union(cores)
def band(w):
    ls=LineString(w['path']); th=w['thickness']
    return ls.buffer(max(th,0.002)/2,cap_style=2,join_style=2)
walls=[band(w) for w in L['walls']]
wu=unary_union(walls)
free=OUT.difference(facband).difference(coreU).difference(wu)
regs=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.02]
print('regions',len(regs),'labels',len(L['labels']))
# assign labels to regions
def reg_at(pt):
    p=Point(pt)
    for i,g in enumerate(regs):
        if g.covers(p): return i
    return None
lab_reg=[]; used=set()
for lab in L['labels']:
    i=reg_at(lab['at'])
    if i is None: print('LABEL NOT IN REGION',lab)
    else:
        if i in used: print('DUP LABEL REGION',i,lab)
        used.add(i); lab_reg.append((i,lab))
unlabeled=[(round(g.area,2)) for j,g in enumerate(regs) if j not in used]
print('unlabeled regions area',unlabeled)
# unit areas
ua=defaultdict(float); ucount=defaultdict(int)
for i,lab in lab_reg:
    if 'unit' in lab:
        ua[lab['unit']]+=regs[i].area; ucount[lab['unit']]+=1
tg={0:34,1:99,2:134,3:43,4:53,5:101}
print('--- unit net areas (world, rounded) ---')
for u in sorted(ua):
    print(u,round(ua[u],2),'target',tg[u],'diff%',round(100*(ua[u]-tg[u])/tg[u],2))
# demising: unit regions must not touch core directly
print('--- demising (min dist unit region -> core) ---')
mind=1e9
for i,lab in lab_reg:
    if 'unit' in lab:
        d=regs[i].distance(coreU)
        mind=min(mind,d)
        if d<0.05: print('TOUCHES CORE',lab['type'],lab.get('unit'),round(d,3))
print('min dist',round(mind,3))
# daylight: living/bedroom must touch facade band
print('--- daylight ---')
for i,lab in lab_reg:
    if lab['type'] in ('living','bedroom'):
        if regs[i].distance(facband)>0.05:
            print('NO FACADE',lab)
# doors: on wall, connect two regions
print('--- doors ---')
def nearest_wall_dir(pt):
    p=Point(pt); best=None;bd=1e9
    for w in L['walls']:
        ls=LineString(w['path']); d=ls.distance(p)
        if d<bd: bd=d;best=w
    return best,bd
# region adjacency via door: offset perpendicular
def side_region(pt,normal,off):
    q=Point(pt[0]+normal[0]*off,pt[1]+normal[1]*off)
    for i,g in enumerate(regs):
        if g.covers(q): return i
    return None
ent_ok=defaultdict(bool)
for dr in L['doors']:
    pt=dr['at']; w,d=nearest_wall_dir(pt)
    if d>0.12: print('DOOR OFF WALL',dr,round(d,3)); continue
    ls=LineString(w['path'])
    # direction: find segment nearest
    coords=list(ls.coords); seg=None;sd=1e9
    for a,b in zip(coords[:-1],coords[1:]):
        s=LineString([a,b]); dd=s.distance(Point(pt))
        if dd<sd: sd=dd;seg=(a,b)
    a,b=seg; dx=b[0]-a[0];dy=b[1]-a[1];ln=math.hypot(dx,dy)
    nx,ny=-dy/ln,dx/ln
    r1=side_region(pt,(nx,ny),0.25); r2=side_region(pt,(nx,ny),-0.25)
    if r1 is None or r2 is None or r1==r2:
        print('DOOR BAD CONNECT',dr,r1,r2)
    if dr['kind']=='entrance':
        # one side public corridor (label without unit), other unit
        labs={i:lab for i,lab in lab_reg}
        l1=labs.get(r1);l2=labs.get(r2)
        if l1 and l2:
            pub=[l for l in (l1,l2) if 'unit' not in l]
            un=[l for l in (l1,l2) if 'unit' in l]
            if pub and un: ent_ok[un[0]['unit']]=True
            else: print('ENTRANCE NOT unit<->corridor',dr,l1,l2)
print('entrance per unit',dict(ent_ok))
print('ALL ENTRANCES',all(ent_ok[u] for u in range(6)))
