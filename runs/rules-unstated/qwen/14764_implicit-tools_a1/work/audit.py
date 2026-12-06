import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])
core_polys = [(c['type'], Polygon(c['polygon'])) for c in data['cores']]
core_union = unary_union([p for _, p in core_polys])
out = json.load(open('/home/agent/work/layout.json'))
F = out['facade']
facade_band = outline.difference(outline.buffer(-F))
thick = [w for w in out['walls'] if w['thickness'] > 0]
bands = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2) for w in thick]
wall_union = unary_union(bands)
free = outline.difference(unary_union([facade_band, wall_union, core_union]))
zero = [w for w in out['walls'] if w['thickness'] == 0]
if zero:
    free = free.difference(unary_union([LineString(w['path']).buffer(1e-6) for w in zero]))
polys = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area > 1e-4]
spaces = []
for g in polys:
    lab = next((l for l in out['labels'] if g.contains(Point(l['at']))), None)
    spaces.append((g, lab))
    if lab is None:
        print('UNLABELED SPACE', round(g.area,3))

def space_at(p):
    for i,(g,lab) in enumerate(spaces):
        if g.contains(p): return i
    return None

# --- door checks ---
print('--- doors ---')
edges = set()
for d in out['doors']:
    p = Point(d['at'])
    host = None
    for w in out['walls']:
        ls = LineString(w['path'])
        if ls.distance(p) < 0.055:
            host = w; break
    if host is None:
        print('NO HOST WALL', d); continue
    ls = LineString(host['path'])
    # local direction
    coords = list(ls.coords)
    seg = None
    for a,b in zip(coords, coords[1:]):
        if LineString([a,b]).distance(p) < 0.055:
            seg = (a,b); break
    dx,dy = seg[1][0]-seg[0][0], seg[1][1]-seg[0][1]
    L = math.hypot(dx,dy); ux,uy = dx/L, dy/L
    hw = d['width']/2
    e1 = (d['at'][0]-ux*hw, d['at'][1]-uy*hw)
    e2 = (d['at'][0]+ux*hw, d['at'][1]+uy*hw)
    open_ls = LineString([e1,e2])
    # opening must lie on host wall extent
    if ls.distance(Point(e1)) > 0.06 or ls.distance(Point(e2)) > 0.06:
        print('OPENING BEYOND WALL END', d)
    # conflict with other walls
    for w2 in out['walls']:
        if w2 is host or w2['thickness']==0: continue
        b2 = LineString(w2['path']).buffer(w2['thickness']/2, cap_style=2, join_style=2)
        if open_ls.buffer(0.02).intersects(b2):
            print('OPENING HITS OTHER WALL', d, 'vs', w2['path'])
    # sides
    nx,ny = -uy, ux
    off = host['thickness']/2 + 0.06
    s1 = space_at(Point(d['at'][0]+nx*off, d['at'][1]+ny*off))
    s2 = space_at(Point(d['at'][0]-nx*off, d['at'][1]-ny*off))
    n1 = spaces[s1][1] if s1 is not None else None
    n2 = spaces[s2][1] if s2 is not None else None
    print(f"{d['kind']:8s} w={d['width']} connects {n1} <-> {n2}")
    if s1 is None or s2 is None:
        print('  DOOR SIDE NOT IN SPACE', d)
    else:
        edges.add((min(s1,s2), max(s1,s2)))
    if d['kind']=='entrance':
        us = {n1.get('unit') if n1 else None, n2.get('unit') if n2 else None}
        if None not in us or len(us)!=2:
            print('  ENTRANCE DOES NOT JOIN PUBLIC+UNIT', d)

# --- open (zero-thickness) connections ---
for w in zero:
    ls = LineString(w['path'])
    coords = list(ls.coords)
    for a,b in zip(coords, coords[1:]):
        dx,dy = b[0]-a[0], b[1]-a[1]; L=math.hypot(dx,dy)
        nx,ny = -dy/L, dx/L
        for t in (0.25,0.5,0.75):
            mx,my = a[0]+dx*t, a[1]+dy*t
            s1 = space_at(Point(mx+nx*0.05, my+ny*0.05))
            s2 = space_at(Point(mx-nx*0.05, my-ny*0.05))
            if s1 is not None and s2 is not None and s1!=s2:
                edges.add((min(s1,s2),max(s1,s2)))

# --- connectivity per unit ---
print('--- connectivity ---')
import collections
adj = collections.defaultdict(set)
for a,b in edges:
    adj[a].add(b); adj[b].add(a)
for u in (0,1):
    ent = [i for i,(g,l) in enumerate(spaces) if l and l.get('unit')==u and l['type']=='corridor']
    rooms = [i for i,(g,l) in enumerate(spaces) if l and l.get('unit')==u]
    seen=set(); stack=list(ent)
    while stack:
        x=stack.pop()
        if x in seen: continue
        seen.add(x)
        stack += list(adj[x]-seen)
    missing = [spaces[i][1] for i in rooms if i not in seen]
    print('unit',u,'unreachable:',missing)
# public corridor touches stair?
pub = [g for g,l in spaces if l and l['type']=='corridor' and 'unit' not in l]
stair = dict(core_polys)['staircase']
print('corridor touches stair:', any(g.distance(stair) < 0.02 for g in pub))

# --- facade contact for habitable rooms ---
print('--- windows ---')
inner = outline.buffer(-F)
for g,l in spaces:
    if l and l['type'] in ('living','bedroom','kitchen'):
        touches = g.distance(outline.boundary) < F + 0.02
        if not touches:
            print('NO FACADE:', l)

# --- demising: unit0 vs unit1 adjacency without wall ---
print('--- demising ---')
u0 = unary_union([g for g,l in spaces if l and l.get('unit')==0])
u1 = unary_union([g for g,l in spaces if l and l.get('unit')==1])
print('unit0/unit1 gap distance:', round(u0.distance(u1),3))
pubu = unary_union(pub)
for u,uu in ((0,u0),(1,u1)):
    # unit touching core without wall?
    for t,cp in core_polys:
        if uu.distance(cp) < 0.02:
            print(f'unit{u} TOUCHES CORE {t} (check wall)')
print('max wall thickness', max(w['thickness'] for w in out['walls']), 'facade', F)
print('coords decimals ok:', all(round(c,2)==c for w in out['walls'] for pt in w['path'] for c in pt))
