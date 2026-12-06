import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from collections import defaultdict

D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(D['outline'])
cores=[Polygon(c['polygon']) for c in D['cores']]
core_union=unary_union(cores)
FAC=L['facade']
targets={p['unit_index']:p['net_area'] for p in D['programme']}
rooms_req={p['unit_index']:p['rooms'] for p in D['programme']}

def band(w):
    t=w['thickness']; path=w['path']
    if t<=0: return LineString(path).buffer(0.0005,cap_style=3)
    return LineString(path).buffer(t/2.0,cap_style=2,join_style=2)

facade_band=outline.difference(outline.buffer(-FAC))
wu=unary_union([band(w) for w in L['walls']])
free=outline.difference(facade_band).difference(core_union).difference(wu)
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]

def comp_of(pt):
    for i,c in enumerate(comps):
        if c.buffer(0.03).contains(Point(pt)): return i
    return -1

# label validity: clear of walls & facade
print('=== label clearance ===')
bad=0
for lb in L['labels']:
    p=Point(lb['at'])
    if facade_band.buffer(0.001).contains(p) or wu.buffer(0.001).contains(p) or core_union.buffer(0.001).contains(p):
        print('  LABEL IN WALL/CORE:',lb); bad+=1
    if not outline.contains(p):
        print('  LABEL OUTSIDE OUTLINE:',lb); bad+=1
print('  bad labels:',bad)

# assign spaces
unit_area=defaultdict(float); comp_info=[]; unassigned=[]
unit_rooms=defaultdict(list)
for c in comps:
    found=None
    for lb in L['labels']:
        if c.buffer(0.03).contains(Point(lb['at'])):
            found=lb; break
    if found is None:
        unassigned.append((round(c.area,2),tuple(round(v,2) for v in c.centroid.coords[0])))
    else:
        comp_info.append((found['type'],found.get('unit'),round(c.area,2)))
        if found.get('unit') is not None:
            unit_area[found['unit']]+=c.area
            unit_rooms[found['unit']].append(found['type'])
print('=== unit net areas ===')
for uid in sorted(targets):
    print(f'  unit{uid}: {unit_area[uid]:6.2f}  target {targets[uid]}  diff {unit_area[uid]-targets[uid]:+5.2f}')
print('  unassigned:',unassigned)
print('  public corridor:',round(sum(a for t,u,a in comp_info if u is None),2))

# room convention check
print('=== room convention ===')
for uid in sorted(targets):
    rs=unit_rooms[uid]
    nbed=rs.count('bedroom'); nliv=rs.count('living'); nkit=rs.count('kitchen')
    conv=nbed+nliv+0.5*nkit
    print(f'  unit{uid}: beds={nbed} living={nliv} kitchen={nkit} -> {conv} (req {rooms_req[uid]}) types={sorted(rs)}')

# door on wall check
print('=== doors on walls ===')
bad=0
for dr in L['doors']:
    p=Point(dr['at'])
    dmin=min((LineString(w['path']).distance(p) for w in L['walls'] if w['thickness']>0), default=99)
    if dmin>0.12:
        print('  DOOR OFF WALL:',dr,'dist',round(dmin,3)); bad+=1
print('  bad doors:',bad)

# walls crossing core interior
print('=== walls vs cores ===')
for i,w in enumerate(L['walls']):
    b=band(w)
    ov=b.intersection(core_union).area
    if ov>0.3:
        print(f'  wall {i} overlaps core area {ov:.2f}')

# connectivity: cut all doors
def door_cut(dr):
    p=Point(dr['at']); best=None;bd=1e9
    for w in L['walls']:
        if w['thickness']<=0: continue
        d=LineString(w['path']).distance(p)
        if d<bd: bd=d;best=w
    if best is None or bd>0.2: return None
    path=best['path'];t=best['thickness']
    seg=None;sd=1e9
    for i in range(len(path)-1):
        s=LineString([path[i],path[i+1]]);dd=s.distance(p)
        if dd<sd: sd=dd;seg=(path[i],path[i+1])
    p0=np.array(seg[0]);p1=np.array(seg[1]);d=p1-p0;d=d/np.linalg.norm(d)
    n=np.array([-d[1],d[0]]);c=np.array(dr['at']);hw=dr['width']/2;ht=t/2+0.06
    return Polygon([c-d*hw-n*ht,c+d*hw-n*ht,c+d*hw+n*ht,c-d*hw+n*ht])

cuts=[door_cut(dr) for dr in L['doors']]; cuts=[c for c in cuts if c]
wu2=wu.difference(unary_union(cuts))
free2=outline.difference(facade_band).difference(core_union).difference(wu2)
comps2=[g for g in (free2.geoms if free2.geom_type=='MultiPolygon' else [free2]) if g.area>0.05]
def comp2(pt):
    for i,c in enumerate(comps2):
        if c.buffer(0.03).contains(Point(pt)): return i
    return -1
print('=== connectivity (all doors cut) ===')
uc=defaultdict(set); cu=defaultdict(set)
for lb in L['labels']:
    if lb.get('unit') is None: continue
    ci=comp2(lb['at']); uc[lb['unit']].add(ci); cu[ci].add(lb['unit'])
ok=True
for uid,cs in uc.items():
    if len(cs)!=1 or -1 in cs: print(f'  unit{uid} not internally connected {cs}'); ok=False
pub=[lb for lb in L['labels'] if lb.get('unit') is None]
for ci,us in cu.items():
    if len(us)>1:
        # mixing allowed only through a public corridor label in same component
        has_pub=any(comp2(p['at'])==ci for p in pub)
        if not has_pub: print(f'  comp {ci} mixes units {us} WITHOUT public space'); ok=False
        else: print(f'  comp {ci} units {us} share public landing (OK)')
for uid,cs in uc.items():
    ci=list(cs)[0]
    if not any(comp2(p['at'])==ci for p in pub):
        print(f'  unit{uid} not connected to public corridor'); ok=False
print('  all-door connectivity OK' if ok else '  all-door connectivity FAIL')
print('  num components (all doors):',len(comps2))

# demising intact: cut ROOM doors only -> units must not mix
rcuts=[door_cut(dr) for dr in L['doors'] if dr['kind']=='room']
rcuts=[c for c in rcuts if c]
wu3=wu.difference(unary_union(rcuts))
free3=outline.difference(facade_band).difference(core_union).difference(wu3)
comps3=[g for g in (free3.geoms if free3.geom_type=='MultiPolygon' else [free3]) if g.area>0.05]
def comp3(pt):
    for i,c in enumerate(comps3):
        if c.buffer(0.03).contains(Point(pt)): return i
    return -1
print('=== demising intact (room doors only) ===')
uc3=defaultdict(set); cu3=defaultdict(set)
for lb in L['labels']:
    if lb.get('unit') is None: continue
    ci=comp3(lb['at']); uc3[lb['unit']].add(ci); cu3[ci].add(lb['unit'])
ok3=True
for uid,cs in uc3.items():
    if len(cs)!=1 or -1 in cs: print(f'  unit{uid} rooms not connected {cs}'); ok3=False
for ci,us in cu3.items():
    if len(us)>1: print(f'  DEMISING BREACH comp {ci} units {us}'); ok3=False
print('  demising OK' if ok3 else '  demising FAIL')

# daylight: habitable rooms must touch facade band
print('=== daylight (habitable rooms touch facade) ===')
outer_edge=outline.boundary
bad=0
for c in comps:
    lb=lab=None
    for l in L['labels']:
        if c.buffer(0.03).contains(Point(l['at'])): lb=l; break
    if lb and lb['type'] in ('living','bedroom','kitchen','dining'):
        if c.distance(outer_edge)>0.35:
            print('  NO FACADE:',lb['type'],lb.get('unit'),round(c.area,2)); bad+=1
print('  rooms without facade:',bad)

# min room areas
print('=== min habitable area ===')
mn={}
for t,u,a in comp_info:
    if u is None: continue
    mn[t]=min(mn.get(t,1e9),a)
print('  ',{k:round(v,2) for k,v in mn.items()})
