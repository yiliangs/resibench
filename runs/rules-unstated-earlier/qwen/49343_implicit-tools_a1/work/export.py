import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, split

src = open('/home/agent/work/build.py').read().split('# ---- measure ----')[0]
ns = {}; exec(src, ns)
walls = ns['walls']; labels = ns['labels']; doors = ns['doors']
to_xy = ns['to_xy']; to_st = ns['to_st']; outline = ns['outline']; inner = ns['inner']
core_union = ns['core_union']; F = ns['F']

def R(v): return round(v+0.0, 2)
# round wall paths
rwalls = []
for path, th in walls:
    rp = [[R(x), R(y)] for x, y in path]
    # dedupe consecutive identical
    cp = [rp[0]]
    for p in rp[1:]:
        if p != cp[-1]: cp.append(p)
    if len(cp) >= 2:
        rwalls.append({"path": cp, "thickness": round(th, 2)})
rlabels = [{"at": [R(to_xy(s,t)[0]), R(to_xy(s,t)[1])], "type": typ, **({"unit": u} if u is not None else {})} for s,t,typ,u in labels]
rdoors = [{"at": [R(to_xy(s,t)[0]), R(to_xy(s,t)[1])], "width": round(w,2), "kind": kind} for s,t,w,kind,o in doors]

# ---- validate with rounded geometry ----
def band(path, th):
    return LineString(path).buffer(th/2, cap_style=2, join_style=2, mitre_limit=10)
wu = unary_union([band(w['path'], w['thickness']) for w in rwalls if w['thickness'] > 0])
free = inner.difference(wu).difference(core_union)
parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
for w in rwalls:
    if w['thickness'] == 0:
        zl = LineString(w['path']); np = []
        for g in parts:
            if g.intersects(zl):
                try:
                    sp = split(g, zl); np.extend([x for x in sp.geoms if x.geom_type=='Polygon'])
                except Exception: np.append(g)
            else: np.append(g)
        parts = np
spaces = parts

def space_of(pt):
    for i, sp in enumerate(spaces):
        if sp.contains(Point(pt)): return i
    return None

# label assignment
lab_space = []
unit_area = {0:0.,1:0.,2:0.,3:0.}
space_labels = {}
for L in rlabels:
    idx = space_of(L['at'])
    lab_space.append((L, idx))
    if idx is None:
        print('LABEL NOT IN ANY SPACE:', L)
    else:
        space_labels.setdefault(idx, []).append(L)
for i, sp in enumerate(spaces):
    ls = space_labels.get(i, [])
    for L in ls:
        u = L.get('unit')
        if u is not None and L['type'] != 'balcony':
            unit_area[u] += sp.area
print('NET (rounded):', {k: round(v,2) for k,v in unit_area.items()}, 'sum', round(sum(unit_area.values()),2))
# rooms per unit
from collections import defaultdict
rooms = defaultdict(list)
for i, sp in enumerate(spaces):
    for L in space_labels.get(i, []):
        if L.get('unit') is not None:
            rooms[L['unit']].append((L['type'], round(sp.area,2)))
for u in sorted(rooms):
    print('unit', u, sorted(rooms[u]))
# unlabelled
unl = [(round(sp.area,3)) for i,sp in enumerate(spaces) if i not in space_labels]
print('unlabelled spaces:', unl)
# multiple labels in one space
for i, ls in space_labels.items():
    if len(ls) > 1:
        print('MULTI-LABEL space', i, [(l['type'],l.get('unit')) for l in ls])

# door validation: each door on a wall centreline, connects two spaces
print('--- doors ---')
# build graph
adj = defaultdict(set)
for D in rdoors:
    pt = D['at']; wdt = D['width']
    # find wall containing pt
    onwall = None
    for w in rwalls:
        if w['thickness'] == 0: continue
        ls = LineString(w['path'])
        if ls.distance(Point(pt)) < 0.02:
            onwall = w; break
    if onwall is None:
        print('DOOR NOT ON WALL:', D); continue
    # direction
    p = onwall['path']
    dx = p[-1][0]-p[0][0]; dy = p[-1][1]-p[0][1]
    L = math.hypot(dx,dy); ux,uy = dx/L, dy/L
    # probe points just off wall on both sides, at door centre
    nx,ny = -uy, ux
    eps = onwall['thickness']/2 + 0.03
    a = space_of((pt[0]+nx*eps, pt[1]+ny*eps))
    b = space_of((pt[0]-nx*eps, pt[1]-ny*eps))
    la = space_labels.get(a,[]); lb = space_labels.get(b,[])
    fa = la[0]['type'] if la else '?'
    fb = lb[0]['type'] if lb else '?'
    ua = la[0].get('unit') if la else None
    ub = lb[0].get('unit') if lb else None
    print(f"door {D['kind']:8s} at {pt} w={wdt} -> {fa}(u{ua}) | {fb}(u{ub})  spaces {a},{b}")
    if a is not None and b is not None and a!=b:
        adj[a].add(b); adj[b].add(a)
    else:
        print('   DOOR DOES NOT CONNECT TWO SPACES')

# open-plan adjacency (zero-thickness walls)
for w in rwalls:
    if w['thickness'] == 0:
        p = w['path']; mx = (p[0][0]+p[-1][0])/2; my = (p[0][1]+p[-1][1])/2
        dx = p[-1][0]-p[0][0]; dy = p[-1][1]-p[0][1]; L = math.hypot(dx,dy); nx,ny = -dy/L,dx/L
        a = space_of((mx+nx*0.05, my+ny*0.05)); b = space_of((mx-nx*0.05, my-ny*0.05))
        if a is not None and b is not None and a!=b:
            adj[a].add(b); adj[b].add(a)
            print('open-plan link spaces', a, b)

# connectivity: each unit room reachable from its entrance
print('--- connectivity ---')
# entrance spaces per unit
ent_space = {}
for D in rdoors:
    if D['kind']=='entrance':
        pt=D['at']
        for w in rwalls:
            if w['thickness']>0 and LineString(w['path']).distance(Point(pt))<0.02:
                p=w['path']; dx=p[-1][0]-p[0][0]; dy=p[-1][1]-p[0][1]; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
                eps=w['thickness']/2+0.03
                a=space_of((pt[0]+nx*eps,pt[1]+ny*eps)); b=space_of((pt[0]-nx*eps,pt[1]-ny*eps))
                for s in (a,b):
                    ls=space_labels.get(s,[])
                    if ls and ls[0].get('unit') is not None:
                        ent_space[ls[0]['unit']]=s
for u in sorted(rooms):
    start=ent_space.get(u)
    seen=set(); stack=[start]
    while stack:
        x=stack.pop()
        if x in seen or x is None: continue
        seen.add(x); stack.extend(adj[x])
    # unit spaces
    uspaces={i for i,sp in enumerate(spaces) for L in space_labels.get(i,[]) if L.get('unit')==u and L['type']!='balcony'}
    missing=uspaces-seen
    print('unit',u,'entrance space',start,'reachable',len(uspaces & seen),'/',len(uspaces),'missing',missing)

out = {"facade": F, "walls": rwalls, "labels": rlabels, "doors": rdoors}
json.dump(out, open('/home/agent/work/layout.json','w'), separators=(',',':'))
print('wrote layout.json:', len(rwalls),'walls',len(rlabels),'labels',len(rdoors),'doors')
