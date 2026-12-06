import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from collections import defaultdict

inp=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(inp['outline'])
FAC=lay['facade']
interior=outline.buffer(-FAC)
cores=[]
for c in inp['cores']:
    p=c['polygon']; cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
coreU=unary_union(cores)
walls=[(w['path'],w['thickness']) for w in lay['walls']]
labels=[(l['at'][0],l['at'][1],l['type'],l.get('unit')) for l in lay['labels']]
doors=[(d['at'][0],d['at'][1],d['width'],d['kind']) for d in lay['doors']]

def wall_region(openings=False):
    regs=[]
    for path,t in walls:
        if openings and t==0: continue
        tt=t if t>0 else 0.002
        regs.append(LineString(path).buffer(tt/2,cap_style=2,join_style=2))
    wr=unary_union(regs)
    if openings:
        ops=[]
        for (u,v,w,k) in doors:
            best=None;bd=1e9
            for path,t in walls:
                ls=LineString(path);d=ls.distance(Point(u,v))
                if d<bd:bd=d;best=(path,t)
            path,t=best;ls=LineString(path);s=ls.project(Point(u,v));eps=0.05
            p1=ls.interpolate(max(0,s-eps));p2=ls.interpolate(min(ls.length,s+eps))
            dx=p2.x-p1.x;dy=p2.y-p1.y;n=math.hypot(dx,dy);dx/=n;dy/=n
            tt=(t if t>0 else 0.002)+0.06;nx=-dy;ny=dx;hw=w/2;ht=tt/2
            ops.append(Polygon([(u+dx*hw+nx*ht,v+dy*hw+ny*ht),(u+dx*hw-nx*ht,v+dy*hw-ny*ht),
                     (u-dx*hw-nx*ht,v-dy*hw-ny*ht),(u-dx*hw+nx*ht,v-dy*hw+ny*ht)]))
        wr=wr.difference(unary_union(ops))
    return wr

def comps(wr):
    av=interior.difference(coreU).difference(wr)
    ps=list(av.geoms) if av.geom_type=='MultiPolygon' else [av]
    return [p for p in ps if p.area>0.05]
def cof(ps,u,v):
    p=Point(u,v)
    for i,q in enumerate(ps):
        if q.covers(p):return i
    return None

solid=comps(wall_region(False))
prog={p['unit_index']:p for p in inp['programme']}
print('=== PER-UNIT (real coords) ===')
ur={}
for p in solid:
    lab=None
    for (u,v,t,un) in labels:
        if p.covers(Point(u,v)):lab=(t,un);break
    if lab and lab[1] is not None:
        ur.setdefault(lab[1],[]).append((lab[0],p.area))
ok=True
for un in sorted(ur):
    rs=ur[un];tot=sum(a for _,a in rs)
    nroom=sum(1 for t,_ in rs if t in('living','bedroom'))+(0.5 if any(t=='kitchen' for t,_ in rs) else 0)
    tgt=prog[un]['net_area'];want=prog[un]['rooms']
    dev=100*(tot-tgt)/tgt
    flag='OK' if abs(dev)<=10 and nroom==want else 'CHECK'
    if flag=='CHECK':ok=False
    print(f'unit {un}: net={tot:.1f}/{tgt} ({dev:+.1f}%) rooms={nroom}/{want} {flag}')
    print('   ',[(t,round(a,1)) for t,a in rs])
# labels in wall
for (u,v,t,un) in labels:
    if cof(solid,u,v) is None: print('LABEL IN WALL:',t,un);ok=False
# doors on wall
wr=wall_region(False)
for (u,v,w,k) in doors:
    if not wr.buffer(0.03).covers(Point(u,v)):print('DOOR OFF WALL:',k,round(u,2),round(v,2));ok=False
# core clearance: no room component overlaps core interior
for p in solid:
    if p.intersection(coreU).area>0.01:print('ROOM OVERLAPS CORE');ok=False
# walls inside outline (allow facade band)
for path,t in walls:
    ls=LineString(path)
    if not outline.buffer(0.01).covers(ls):print('WALL OUTSIDE OUTLINE');ok=False
# corridor width & escape connectivity
cor=[p for p in solid if any(p.covers(Point(u,v)) and t=='corridor' and un is None for (u,v,t,un) in labels)]
if cor:
    c=max(cor,key=lambda p:p.area)
    er=c.buffer(-0.6)
    print('corridor area',round(c.area,1),'eroded(0.6) parts',len(er.geoms) if er.geom_type=='MultiPolygon' else (0 if er.is_empty else 1))
# entrance connects unit to corridor
op=comps(wall_region(True))
def oc(u,v):return cof(op,u,v)
coridx=[i for i,p in enumerate(solid) if any(p.covers(Point(u,v)) and t=='corridor' and un is None for (u,v,t,un) in labels)]
coroc={oc(*solid[i].representative_point().coords[0]) for i in coridx}
for un in sorted(ur):
    rooms=[(u,v,t) for (u,v,t,uu) in labels if uu==un]
    reach=set()
    for (u,v,w,k) in doors:
        if k!='entrance':continue
        o=oc(u,v)
        if o in coroc and any(oc(ru,rv)==o for ru,rv,_ in rooms):
            reach|={t for ru,rv,t in rooms if oc(ru,rv)==o}
    miss=[t for _,_,t in rooms if t not in reach]
    if miss:print(f'unit {un} NOT reachable via entrance:',miss);ok=False
print('ALL CHECKS PASS' if ok else 'ISSUES FOUND')
