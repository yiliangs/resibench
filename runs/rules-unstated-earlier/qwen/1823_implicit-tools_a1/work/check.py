import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely.validation import make_valid

DATA = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(DATA['outline'])
FAC = L['facade']
interior = outline.buffer(-FAC, join_style=2)
facade_band = outline.difference(interior)

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict): return Polygon(p['exterior'])  # fill stair void: kept clear
    return Polygon(p)
cores = [core_poly(c) for c in DATA['cores']]
core_union = unary_union(cores)

wall_polys = []
wall_lines = []
for w in L['walls']:
    ls = LineString(w['path'])
    wall_lines.append((ls, w['thickness']))
    if w['thickness'] > 0:
        wall_polys.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
wall_union = unary_union(wall_polys)

free = interior.difference(core_union).difference(wall_union)
free = make_valid(free)
faces = []
if free.geom_type == 'Polygon': faces = [free]
elif free.geom_type == 'MultiPolygon': faces = list(free.geoms)
else:
    for g in free.geoms:
        if g.geom_type == 'Polygon': faces.append(g)
faces = [f for f in faces if f.area > 0.05]

# assign labels
prog = {p['unit_index']: p for p in DATA['programme']}
unit_area = {}
face_info = []
unlabeled = []
for f in faces:
    hit = None
    for lb in L['labels']:
        if f.covers(Point(lb['at'])):
            hit = lb; break
    if hit is None:
        unlabeled.append(f)
        face_info.append((f, None))
    else:
        face_info.append((f, hit))
        un = hit.get('unit')
        if un is not None:
            unit_area[un] = unit_area.get(un, 0) + f.area

print('=== UNIT NET AREAS ===')
for i in sorted(prog):
    got = unit_area.get(i, 0)
    tgt = prog[i]['net_area']
    print(f'unit {i}: rooms={prog[i]["rooms"]} target={tgt} got={got:.2f} diff={got-tgt:+.2f} ({100*(got-tgt)/tgt:+.1f}%)')
print('total unit net:', round(sum(unit_area.values()),2), 'target', sum(p['net_area'] for p in prog.values()))
print('unlabeled faces:', len(unlabeled), 'area', round(sum(f.area for f in unlabeled),2))
for f in unlabeled:
    print('  unlabeled at', [round(f.centroid.x,2), round(f.centroid.y,2)], 'area', round(f.area,2))

# label validity: not in wall/facade/core
print('=== LABEL CHECK ===')
for lb in L['labels']:
    p = Point(lb['at'])
    bad = []
    if not interior.covers(p): bad.append('outside interior')
    if wall_union.covers(p): bad.append('in wall')
    if core_union.covers(p): bad.append('in core')
    if bad: print('  BAD label', lb, bad)

# room counts
print('=== ROOM COUNTS ===')
from collections import defaultdict
cnt = defaultdict(lambda: defaultdict(int))
for f, hit in face_info:
    if hit and hit.get('unit') is not None:
        cnt[hit['unit']][hit['type']] += 1
for i in sorted(prog):
    r = prog[i]['rooms']
    exp_bed = int(round(r - 1.5))
    cc = cnt[i]
    ok = cc.get('living',0)==1 and cc.get('bedroom',0)==exp_bed and cc.get('kitchen',0)==1
    print(f'unit {i}: {dict(cc)} expect bed={exp_bed} living=1 kitchen=1 -> {"OK" if ok else "MISMATCH"}')

# connectivity via doors (face adjacency graph)
print('=== CONNECTIVITY ===')
import collections
def face_at(pt):
    for j,(f,hit) in enumerate(face_info):
        if f.covers(pt): return j
    return None
adj = collections.defaultdict(set)
door_info = []
for dr in L['doors']:
    p = Point(dr['at'])
    best=None; bd=1e9
    for ls,t in wall_lines:
        dd=ls.distance(p)
        if dd<bd: bd=dd; best=(ls,t)
    if best is None or bd>0.12:
        print('  door not on wall:',dr,'dist',round(bd,3)); continue
    ls,t=best
    pr=ls.project(p)
    pa=ls.interpolate(max(0,pr-0.02)); pb=ls.interpolate(min(ls.length,pr+0.02))
    dx,dy=pb.x-pa.x,pb.y-pa.y; n=math.hypot(dx,dy) or 1
    nx,ny=-dy/n,dx/n
    off=t/2+0.08
    s1=Point(dr['at'][0]+nx*off, dr['at'][1]+ny*off)
    s2=Point(dr['at'][0]-nx*off, dr['at'][1]-ny*off)
    f1,f2=face_at(s1),face_at(s2)
    door_info.append((dr,f1,f2))
    if f1 is not None and f2 is not None and f1!=f2:
        adj[f1].add(f2); adj[f2].add(f1)
    else:
        print('  door connects same/none face:',dr,f1,f2)
corr_nodes=[j for j,(f,h) in enumerate(face_info) if h and h['type']=='corridor' and h.get('unit') is None]
seen=set(corr_nodes); stack=list(corr_nodes)
while stack:
    x=stack.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); stack.append(y)
unreach=[(h,round(f.area,2)) for j,(f,h) in enumerate(face_info) if h and j not in seen]
print('corridor faces:',len(corr_nodes),'reachable:',len(seen),'/',len(face_info))
print('  UNREACHABLE:',unreach if unreach else 'none')
# entrance per unit: each unit must have an entrance door linking it to corridor/core
ent_units=set()
for dr,f1,f2 in door_info:
    if dr['kind']!='entrance': continue
    hs=[face_info[k][1] for k in (f1,f2) if k is not None]
    for h in hs:
        if h and h.get('unit') is not None: ent_units.add(h['unit'])
print('units with entrance:',sorted(ent_units),'expected',sorted(prog))
# door width vs wall thickness sanity + min room areas
print('=== MIN ROOM AREAS ===')
for f,h in face_info:
    if h and h.get('unit') is not None and f.area<4.0:
        print('  small room',h['type'],'unit',h['unit'],round(f.area,2))
