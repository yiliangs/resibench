import json, math
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from shapely import affinity
from geom import OUT, CORES, DATA
from draw import compute_spaces, wall_band, to_design
import build as b

fac, walls, labels, doors = b.FAC, b.walls, b.labels, b.doors
spaces = compute_spaces(fac, walls, labels)
polys = [p for p,l,n in spaces]
labs = [l for p,l,n in spaces]

def space_at(pt):
    for i,p in enumerate(polys):
        if p.contains(Point(pt)): return i
    return None

bands = [(wall_band(w), w) for w in walls if w['thickness']>0]

def door_sides(dr):
    at = Point(dr['at'])
    # find wall containing point
    cand = [(band,w) for band,w in bands if band.buffer(0.02).contains(at)]
    res = set()
    for band,w in cand:
        path = w['path']
        # segment directions near point
        ls = LineString(path)
        # project to get tangent
        d = ls.project(at)
        p1 = ls.interpolate(max(0,d-0.05)); p2 = ls.interpolate(min(ls.length,d+0.05))
        tx,ty = p2.x-p1.x, p2.y-p1.y
        n = math.hypot(tx,ty)
        if n==0: continue
        nx,ny = -ty/n, tx/n
        off = w['thickness']/2 + 0.06
        for s in (1,-1):
            q = (dr['at'][0]+nx*off*s, dr['at'][1]+ny*off*s)
            si = space_at(q)
            if si is not None: res.add(si)
        # also core adjacency
        for ci,c in enumerate(CORES):
            for s in (1,-1):
                q = Point(dr['at'][0]+nx*off*s, dr['at'][1]+ny*off*s)
                if c.buffer(0.02).contains(q): res.add(('core',ci))
    return res, len(cand)

# adjacency graph
adj = {i:set() for i in range(len(polys))}
# zero-thickness open connections
for i in range(len(polys)):
    for j in range(i+1,len(polys)):
        sh = polys[i].boundary.intersection(polys[j].boundary)
        if sh.length > 0.3:
            adj[i].add(j); adj[j].add(i)

problems=[]
for k,dr in enumerate(doors):
    sides, nw = door_sides(dr)
    if nw==0: problems.append(f"door {k} {dr} not in any wall")
    ids = [s for s in sides if isinstance(s,int)]
    for a in ids:
        for bb in ids:
            if a!=bb: adj[a].add(bb); adj[bb].add(a)
    dr['_sides']=sides
    if dr['kind']=='entrance':
        has_unit = any(isinstance(s,int) and labs[s] and 'unit' in labs[s] for s in sides)
        has_pub = any(isinstance(s,int) and labs[s] and 'unit' not in labs[s] for s in sides) or any(isinstance(s,tuple) and s[1]==2 for s in sides)
        if not (has_unit and has_pub):
            problems.append(f"entrance door {k} sides={sides} not unit<->public")

# label index
def idx_of(unit,typ=None):
    return [i for i,l in enumerate(labs) if l and l.get('unit')==unit and (typ is None or l['type']==typ)]
pub = [i for i,l in enumerate(labs) if l and 'unit' not in l]

# reachability per unit from entrance
for u in range(DATA['units']):
    ent = [dr for dr in doors if dr['kind']=='entrance' and any(isinstance(s,int) and labs[s] and labs[s].get('unit')==u for s in dr['_sides'])]
    if not ent: problems.append(f"unit {u} no entrance door"); continue
    start = [s for dr in ent for s in dr['_sides'] if isinstance(s,int) and labs[s] and labs[s].get('unit')==u]
    seen=set(start); stack=list(start)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen and labs[y] and labs[y].get('unit')==u:
                seen.add(y); stack.append(y)
    missing=[i for i in idx_of(u) if i not in seen]
    if missing: problems.append(f"unit {u} unreachable rooms: {[labs[i]['type'] for i in missing]}")

# public corridor reaches staircase core (core 2) via door
stair_doors=[dr for dr in doors if any(isinstance(s,tuple) and s[1]==2 for s in dr['_sides'])]
ok=False
for dr in stair_doors:
    if any(isinstance(s,int) and s in pub for s in dr['_sides']): ok=True
if not ok: problems.append("public corridor not connected to staircase by door")

print('spaces:', len(polys), 'doors:', len(doors))
for pr in problems: print('PROBLEM:', pr)
if not problems: print('ALL CONNECTIVITY CHECKS PASSED')
# room minimum areas
for i,l in enumerate(labs):
    if l and l['type']=='bedroom' and polys[i].area < 9: print('small bedroom', l, round(polys[i].area,2))
    if l and l['type']=='bathroom' and polys[i].area < 2.5: print('small bathroom', l, round(polys[i].area,2))
