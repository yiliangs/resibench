import json
import numpy as np
from shapely.geometry import Polygon, box, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely import strtree

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
FAC = lay['facade']
facade_band = outline.difference(outline.buffer(-FAC))
wall_polys=[]; zero_lines=[]
for w in lay['walls']:
    ln=LineString(w['path']); th=w['thickness']
    if th>0:
        wall_polys.append(ln.buffer(th/2, cap_style=2, join_style=2))
    else:
        zero_lines.append(ln)
core_union=unary_union(cores)
blocked=unary_union([facade_band]+wall_polys+[core_union])
free=outline.difference(blocked)
# polygonize free faces with zero lines
lines=[free.boundary]+zero_lines
faces=list(polygonize(unary_union(lines)))
faces=[f for f in faces if f.area>0.2]
print('num faces',len(faces))
# assign labels
tree=strtree.STRtree(faces)
lab_face={}
unit_area={}
unit_rooms={}
problems=[]
for i,lab in enumerate(lay['labels']):
    p=Point(lab['at'])
    idx=tree.query(p)
    found=None
    for j in idx:
        if faces[j].contains(p):
            found=j; break
    if found is None:
        # nearest
        cand=tree.nearest(p)
        found=cand
        problems.append(f'label {i} {lab} not inside a face (dist {faces[cand].distance(p):.3f})')
    lab_face[i]=found
    u=lab.get('unit')
    if u is not None:
        unit_area[u]=unit_area.get(u,0)+faces[found].area
        unit_rooms.setdefault(u,[]).append((lab['type'],found,faces[found].area))
print('UNIT NET AREAS:')
tgt={0:122,1:72,2:72,3:72,4:64}
for u in sorted(unit_area):
    print(f'  unit{u}: {unit_area[u]:.1f}  target {tgt[u]}  dev {unit_area[u]-tgt[u]:+.1f}')
# room counts (living+bedrooms + 0.5*kitchen)
for u in sorted(unit_rooms):
    types=[t for t,_,_ in unit_rooms[u]]
    n=types.count('living')+types.count('bedroom')+0.5*types.count('kitchen')
    print(f'  unit{u} rooms={n} types={types}')
# connectivity graph via doors + zero lines
import collections
adj=collections.defaultdict(set)
for a,b in zip(range(len(faces)),range(len(faces))):
    pass
# zero-line adjacency: faces sharing a zero line
for zl in zero_lines:
    touching=[j for j,f in enumerate(faces) if f.boundary.distance(zl)<0.02 and f.distance(zl)<0.02]
    for a in touching:
        for b in touching:
            if a!=b: adj[a].add(b); adj[b].add(a)
# door adjacency
door_edges=[]
for d in lay['doors']:
    p=Point(d['at'])
    near=[j for j,f in enumerate(faces) if f.distance(p)<0.13]
    # also core adjacency
    core_near = core_union.distance(p)<0.13
    for a in near:
        for b in near:
            if a!=b: adj[a].add(b); adj[b].add(a)
    door_edges.append((d,near,core_near))
# check each unit connected and entrance reaches public corridor or core
pub_faces=set()
for i,lab in enumerate(lay['labels']):
    if lab.get('unit') is None and lab['type']=='corridor':
        pub_faces.add(lab_face[i])
for u in sorted(unit_rooms):
    fs=set(j for _,j,_ in unit_rooms[u])
    # BFS within unit using adj (doors may cross units but restrict)
    start=list(fs)[0]
    seen={start}; stack=[start]
    while stack:
        c=stack.pop()
        for nb in adj[c]:
            if nb in fs and nb not in seen:
                seen.add(nb); stack.append(nb)
    missing=fs-seen
    if missing:
        problems.append(f'unit{u} disconnected rooms: {[unit_rooms[u][k][0] for k in range(len(unit_rooms[u])) if unit_rooms[u][k][1] in missing]}')
    # entrance: any entrance door adjacent to a unit face and (pub face or core)
    ent_ok=False
    for d,near,core_near in door_edges:
        if d['kind']=='entrance' and any(j in fs for j in near):
            if core_near or any(j in pub_faces for j in near):
                ent_ok=True
    if not ent_ok:
        problems.append(f'unit{u} entrance not connected to public corridor/staircase')
print('PROBLEMS:')
for p in problems: print('  -',p)
if not problems: print('  none')
# core clearance: walls intruding into cores
for w in lay['walls']:
    if w['thickness']>0:
        bp=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
        for k,c in enumerate(cores):
            inter=bp.intersection(c).area
            if inter>0.3:
                print(f'  CORE intrusion wall into core{k}: {inter:.3f} m2')
