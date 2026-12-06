import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline'])
FAC=lay['facade']
interior=outline.buffer(-FAC,join_style=2)
facade_band=outline.difference(interior)
core_solids=[]
for c in data['cores']:
    poly=c['polygon']; ext=poly['exterior'] if isinstance(poly,dict) else poly
    core_solids.append(Polygon(ext))
cores_u=unary_union(core_solids)

def wall_poly(w):
    pts=w['path']; t=w['thickness']
    ls=LineString(pts)
    if t<=0:
        return ls.buffer(0.002,cap_style=2,join_style=2)
    return ls.buffer(t/2.0,cap_style=2,join_style=2)

wallpolys=[wall_poly(w) for w in lay['walls']]
walls_u=unary_union(wallpolys)
blocked=unary_union([facade_band,cores_u,walls_u])
free=outline.difference(blocked)
comps=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]

# assign labels
def find_comp(pt):
    p=Point(pt)
    for i,c in enumerate(comps):
        if c.contains(p): return i
    return None

lab_info=[]
unlabelled=[]
for lb in lay['labels']:
    ci=find_comp(lb['at'])
    lab_info.append((lb,ci))
labelled_comps=set(ci for _,ci in lab_info if ci is not None)
for i,c in enumerate(comps):
    if i not in labelled_comps:
        unlabelled.append((i,round(c.area,2),c.centroid.x,c.centroid.y))

# areas per unit
from collections import defaultdict
unit_area=defaultdict(float)
room_areas=[]
for lb,ci in lab_info:
    if ci is None:
        print('LABEL NOT IN ANY ROOM:',lb); continue
    a=comps[ci].area
    room_areas.append((lb.get('unit'),lb['type'],round(a,2)))
    if lb['type']!='balcony' and 'unit' in lb:
        unit_area[lb['unit']]+=a

targets={0:28,1:99,2:65,3:104,4:82,5:116}
print('=== ROOM AREAS ===')
for u,t,a in sorted(room_areas,key=lambda x:(str(x[0]),x[1])):
    print(f'  unit {u} {t:10s} {a:6.2f}')
print('=== UNIT NET vs TARGET ===')
for u in sorted(targets):
    print(f'  unit {u}: net {unit_area[u]:6.2f}  target {targets[u]:4d}  diff {unit_area[u]-targets[u]:+6.2f}')
print('total net',round(sum(unit_area.values()),1))
print('=== UNLABELLED spaces (unused) ===')
for i,a,x,y in sorted(unlabelled,key=lambda z:-z[1]):
    print(f'  comp {i} area {a} at ({x:.1f},{y:.1f})')

# connectivity with doors
def door_cut(d):
    p=Point(d['at']); w=d['width']
    # find nearest wall segment direction
    best=None;bd=1e9
    for wl in lay['walls']:
        if wl['thickness']<=0: continue
        pts=wl['path']
        for a,b in zip(pts[:-1],pts[1:]):
            seg=LineString([a,b])
            dd=seg.distance(p)
            if dd<bd: bd=dd;best=(a,b)
    if best is None or bd>0.3:
        return None
    a,b=best; dx=b[0]-a[0];dy=b[1]-a[1];ln=math.hypot(dx,dy)
    ux,uy=dx/ln,dy/ln
    # rectangle along wall
    L=w/2+0.02; T=0.25
    cx,cy=d['at']
    corners=[(cx+ux*L-uy*T,cy+uy*L+ux*T),(cx+ux*L+uy*T,cy+uy*L-ux*T),
             (cx-ux*L+uy*T,cy-uy*L-ux*T),(cx-ux*L-uy*T,cy-uy*L+ux*T)]
    return Polygon(corners)

cuts=[door_cut(d) for d in lay['doors']]
cuts=[c for c in cuts if c]
walls_real=unary_union([wall_poly(w) for w in lay['walls'] if w['thickness']>0])
walls_cut=walls_real.difference(unary_union(cuts))
blocked2=unary_union([facade_band,cores_u,walls_cut])
free2=outline.difference(blocked2)
comps2=[g for g in (free2.geoms if hasattr(free2,'geoms') else [free2]) if g.area>0.05]
def find_comp2(pt):
    p=Point(pt)
    for i,c in enumerate(comps2):
        if c.contains(p): return i
    return None
# group labels by comp2
groups=defaultdict(list)
for lb in lay['labels']:
    ci=find_comp2(lb['at'])
    groups[ci].append((lb.get('unit'),lb['type']))
print('=== CONNECTIVITY GROUPS (rooms joined by doors) ===')
for ci,mem in groups.items():
    units=set(m[0] for m in mem)
    print(f'  comp {ci}: units={units} rooms={mem}')

print('=== DOOR VALIDATION ===')
bad=0
for d in lay['doors']:
    p=Point(d['at']); best=None;bd=1e9;seglen=0
    for wl in lay['walls']:
        if wl['thickness']<=0: continue
        pts=wl['path']
        for a,b in zip(pts[:-1],pts[1:]):
            seg=LineString([a,b]); dd=seg.distance(p)
            if dd<bd: bd=dd;best=(a,b);seglen=seg.length
    if best is None or bd>0.12:
        print('  DOOR OFF WALL:',d,'dist',round(bd,3)); bad+=1
    elif d['width']>seglen+0.01:
        print('  DOOR WIDER THAN SEGMENT:',d,'seglen',round(seglen,2)); bad+=1
print('  bad doors:',bad)
# label clearance from walls
print('=== LABEL CLEARANCE ===')
for lb in lay['labels']:
    p=Point(lb['at'])
    if facade_band.contains(p) or cores_u.contains(p) or walls_u.contains(p):
        print('  LABEL IN WALL/CORE/FACADE:',lb)
print('=== DAYLIGHT (living/bedroom must touch facade) ===')
for lb,ci in lab_info:
    if ci is None: continue
    if lb['type'] in ('living','bedroom'):
        touches = comps[ci].distance(facade_band) < 0.05
        if not touches:
            print('  NO FACADE:',lb)
print('=== ROOM COUNT CHECK ===')
cnt=defaultdict(lambda: defaultdict(int))
for lb,ci in lab_info:
    if 'unit' in lb: cnt[lb['unit']][lb['type']]+=1
for u in sorted(cnt):
    c=cnt[u]; rooms=c['living']+c['bedroom']+0.5*c['kitchen']
    print(f'  unit {u}: living={c["living"]} bed={c["bedroom"]} kitchen={c["kitchen"]} bath={c["bathroom"]} -> {rooms} rooms')
