import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
out = json.load(open('/home/agent/work/layout.json'))
TH=32.4
def to_local(p):
    x,y=p; c,s=math.cos(math.radians(-TH)),math.sin(math.radians(-TH))
    return (x*c-y*s, x*s+y*c)
outline=Polygon([to_local(p) for p in data['outline']])
cores=[Polygon([to_local(p) for p in c['polygon']]) for c in data['cores']]
FAC=out['facade']
assert FAC<=0.45
walls=[([to_local(p) for p in w['path']], w['thickness']) for w in out['walls']]
for p,t in walls: assert t<=0.45, t
labels=[(to_local(l['at']), l['type'], l.get('unit')) for l in out['labels']]
doors=[(to_local(d['at']), d['width'], d['kind']) for d in out['doors']]

def wp(path,t):
    return LineString(path).buffer(0.001 if t==0 else t/2, cap_style=2, join_style=2)
facade=outline.difference(outline.buffer(-FAC))
wu=unary_union([wp(p,t) for p,t in walls])
cu=unary_union(cores)
free=outline.difference(facade).difference(wu).difference(cu)
rooms=[g for g in (free.geoms if free.geom_type!='Polygon' else [free]) if g.geom_type=='Polygon']

# core clearance: walls must not intrude into core interior
for i,c in enumerate(cores):
    inter=wu.intersection(c)
    if inter.area>0.02: print('WALL INTRUDES CORE', i, data['cores'][i]['type'], round(inter.area,3), tuple(round(v,2) for v in c.bounds))

tot={0:0.0,1:0.0}; used=set(); problems=[]
for pt,ty,u in labels:
    P=Point(pt)
    if wu.contains(P) or facade.contains(P): problems.append(('label in wall',pt,ty))
    found=[r for r in rooms if r.contains(P)]
    if not found: problems.append(('label not in room',pt,ty)); continue
    r=max(found,key=lambda r:r.area)
    if id(r) in used: problems.append(('double label',pt,ty))
    used.add(id(r))
    if u is not None: tot[u]+=r.area
unlab=sum(r.area for r in rooms if id(r) not in used)
print('unit0',round(tot[0],2),'target 102  err %',round(100*(tot[0]-102)/102,1))
print('unit1',round(tot[1],2),'target 116  err %',round(100*(tot[1]-116)/116,1))
print('coverage',round(1-unlab/outline.area,4),'(>=0.95 required)')
# room lookup by label
def room_at(pt):
    P=Point(pt)
    f=[r for r in rooms if r.contains(P)]
    return max(f,key=lambda r:r.area) if f else None
lab_by_room={}
for pt,ty,u in labels:
    r=room_at(pt)
    if r is not None: lab_by_room[id(r)]=(ty,u)
for pt,w,k in doors:
    P=Point(pt)
    cand=[(p,t) for p,t in walls if LineString(p).distance(P)<0.03]
    if not cand: problems.append(('door not on wall',pt,k)); continue
    p,t=cand[0]
    # find segment containing pt, get perpendicular
    seg=None
    for a,b in zip(p[:-1],p[1:]):
        if LineString([a,b]).distance(P)<0.03: seg=(a,b); break
    if seg is None: seg=(p[0],p[1])
    (ax,ay),(bx,by)=seg
    dx,dy=bx-ax,by-ay; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    off=(t/2 if t>0 else 0)+0.06
    s1=room_at((pt[0]-dy*off, pt[1]+dx*off))
    s2=room_at((pt[0]+dy*off, pt[1]-dx*off))
    l1=lab_by_room.get(id(s1)) if s1 is not None else None
    l2=lab_by_room.get(id(s2)) if s2 is not None else None
    if k=='entrance':
        units={l1[1] if l1 else None, l2[1] if l2 else None}
        if None not in units or len(units)!=2:
            problems.append(('entrance not unit<->public',pt,l1,l2))
    else:
        if l1 is None or l2 is None:
            problems.append(('room door side unlabelled',pt,l1,l2))
print('problems:', problems if problems else 'none')
print('counts: walls',len(walls),'labels',len(labels),'doors',len(doors))
