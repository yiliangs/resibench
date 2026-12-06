import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import polygonize, unary_union

data = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(data['outline'])
F = L['facade']
cores = [Polygon(c['polygon']) for c in data['cores']]
inner = OUT.buffer(-F, join_style=2)
walls = L['walls']
wlines = [LineString(w['path']) for w in walls]
U = unary_union([inner.boundary] + wlines + [c.boundary for c in cores])
faces = list(polygonize(U))
wbuf = unary_union([LineString(w['path']).buffer(w['thickness']/2, cap_style=2) for w in walls if w['thickness'] > 0] + cores)
def net(f): return f.difference(wbuf).area

ok = True
def chk(cond, msg):
    global ok
    print(('PASS' if cond else 'FAIL'), msg)
    ok = ok and cond

# 1 walls inside outline (allow tiny rounding)
outside = 0
for w in walls:
    b = LineString(w['path']).buffer(w['thickness']/2, cap_style=2)
    outside = max(outside, b.difference(OUT.buffer(0.02)).area)
chk(outside < 0.05, f'walls within outline (max outside {outside:.4f})')

# 2 core encroachment by walls
enc = 0
for w in walls:
    if w['thickness'] <= 0: continue
    b = LineString(w['path']).buffer(w['thickness']/2, cap_style=2)
    for c in cores:
        enc = max(enc, b.intersection(c).area)
chk(enc < 0.02, f'no wall encroaches core clear interior (max {enc:.4f})')

# 3 labels clear of walls/facade, inside a face
lab_face = {}
for lb in L['labels']:
    p = Point(lb['at'])
    inwall = wbuf.covers(p)
    infacade = not inner.covers(p)
    f = next((f for f in faces if f.covers(p)), None)
    chk(not inwall and not infacade and f is not None, f"label {lb['type']}/{lb.get('unit')} clear & in face")
    if f is not None: lab_face[id(f)] = lb

# 4 areas
targets = {0:47, 1:67, 2:47, 3:66}
tot = {}
for f in faces:
    lb = lab_face.get(id(f))
    if lb: tot.setdefault(lb.get('unit'), []).append((lb['type'], net(f)))
for u, tgt in targets.items():
    s = sum(a for _, a in tot.get(u, []))
    chk(abs(s - tgt) <= max(2.0, 0.05*tgt), f'unit {u} net {s:.2f} vs {tgt}')
    # room convention
    types = [t for t, _ in tot[u]]
    nbed = types.count('bedroom'); nliv = types.count('living'); nkit = types.count('kitchen')
    rooms = nbed + nliv + 0.5*nkit
    exp = 2.5 if u in (0, 2) else 3.5
    chk(rooms == exp, f'unit {u} room count {rooms} == {exp}')
    chk(types.count('bathroom') >= 1, f'unit {u} has bathroom')
    for t, a in tot[u]:
        if t == 'bedroom': chk(a >= 9.5, f'unit {u} bedroom {a:.2f} >= 9.5')
        if t == 'bathroom': chk(a >= 3.0, f'unit {u} bathroom {a:.2f} >= 3.0')

# 5 unused faces
unused = [net(f) for f in faces if id(f) not in lab_face and net(f) > 0.3]
chk(not unused, f'no unused faces >0.3 (found {[round(x,2) for x in unused]})')

# 6 doors on wall + connectivity graph
# build face adjacency via doors and zero-thickness openings
def face_at(p):
    return next((f for f in faces if f.covers(p)), None)
# adjacency
adj = {id(f): set() for f in faces}
for w in walls:
    if w['thickness'] == 0:
        ls = LineString(w['path'])
        for ang in (0,):
            pass
        # sample both sides along the line
        for frac in (0.2, 0.5, 0.8):
            pt = ls.interpolate(frac, normalized=True)
            # normal
            coords = list(w['path']); 
            import numpy as np
            v = np.array(coords[-1]) - np.array(coords[0]); v = v/np.linalg.norm(v)
            nrm = np.array([-v[1], v[0]])
            fa = face_at(Point(pt.x + 0.05*nrm[0], pt.y + 0.05*nrm[1]))
            fb = face_at(Point(pt.x - 0.05*nrm[0], pt.y - 0.05*nrm[1]))
            if fa is not None and fb is not None:
                adj[id(fa)].add(id(fb)); adj[id(fb)].add(id(fa))
door_ok = True
for d in L['doors']:
    p = Point(d['at'])
    on = any(LineString(w['path']).distance(p) <= w['thickness']/2 + 0.03 for w in walls if w['thickness'] > 0)
    if not on: door_ok = False; print('  door not on wall', d)
    import numpy as np
    nb = []
    for ang in range(0, 360, 10):
        q = Point(p.x + 0.35*math.cos(math.radians(ang)), p.y + 0.35*math.sin(math.radians(ang)))
        f = face_at(q)
        if f is not None and id(f) not in nb: nb.append(id(f))
    for i in range(len(nb)):
        for j in range(i+1, len(nb)):
            adj[nb[i]].add(nb[j]); adj[nb[j]].add(nb[i])
chk(door_ok, 'all doors lie on a wall')

# reachability: public corridor face must reach stair core and every unit entrance
corridor_face = next(id(f) for f in faces if lab_face.get(id(f), {}).get('type') == 'corridor' and lab_face.get(id(f), {}).get('unit') is None)
def reach(start):
    seen = {start}; stack = [start]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); stack.append(y)
    return seen
R = reach(corridor_face)
# stair door adjacency to core: check a door touches stair core
stair = cores[1]
stair_door = any(Point(d['at']).distance(stair) < 0.3 for d in L['doors'])
chk(stair_door, 'a door opens to staircase core')
for u in targets:
    # unit entrance door connects corridor to a unit face
    ent = [d for d in L['doors'] if d['kind'] == 'entrance']
    # find unit's hall face reachable
    uf = [id(f) for f in faces if lab_face.get(id(f), {}).get('unit') == u]
    chk(any(x in R for x in uf), f'unit {u} reachable from public corridor')
    # all rooms of unit reachable within unit from its hall
    hall = next((id(f) for f in faces if lab_face.get(id(f), {}).get('unit') == u and lab_face[id(f)]['type'] == 'corridor'), None)
    if hall is not None:
        RU = reach(hall)
        chk(all(x in RU for x in uf), f'unit {u} all rooms reachable from its hall')

print('ALL OK' if ok else 'SOME FAILURES')
