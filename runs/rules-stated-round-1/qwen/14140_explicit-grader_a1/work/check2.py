import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
import build as B

polys, blocked, inner = B.reconstruct()
rooms = []
for p in polys:
    for e in B.L:
        if p.contains(Point(e['at'])):
            rooms.append({'poly': p, 'type': e['type'], 'unit': e.get('unit'), 'at': e['at']})
            break

def room_at(pt):
    for i, r in enumerate(rooms):
        if r['poly'].contains(Point(pt)):
            return i
    return None

def wall_dir(pt):
    best = None
    for path, t in B.WALLS:
        ls = LineString(path)
        d = ls.distance(Point(pt))
        if d <= t/2 + 0.02:
            # direction of nearest segment
            coords = list(ls.coords)
            for i in range(len(coords)-1):
                a, b = np.array(coords[i]), np.array(coords[i+1])
                seg = LineString([a, b])
                if seg.distance(Point(pt)) <= t/2 + 0.02:
                    dv = b-a; dv = dv/np.linalg.norm(dv)
                    if best is None or d < best[0]:
                        best = (d, dv, t)
    return best

# adjacency via doors
adj = {i: set() for i in range(len(rooms))}
door_info = []
for dr in B.DR:
    pt = dr['at']
    wd = wall_dir(pt)
    if wd is None:
        print('  !! door not on wall', pt); continue
    _, dv, t = wd
    nrm = np.array([-dv[1], dv[0]])
    off = t/2 + 0.12
    a = room_at(np.array(pt)+nrm*off)
    b = room_at(np.array(pt)-nrm*off)
    door_info.append((dr, a, b))
    if a is None or b is None:
        print('  !! door connects nothing', pt, a, b)
        continue
    adj[a].add(b); adj[b].add(a)

# open connections (zero-thickness walls)
for path, t in B.WALLS:
    if t > 0: continue
    a, b = np.array(path[0]), np.array(path[1])
    dv = b-a; dv = dv/np.linalg.norm(dv)
    nrm = np.array([-dv[1], dv[0]])
    mid = (a+b)/2
    ra = room_at(mid+nrm*0.1); rb = room_at(mid-nrm*0.1)
    if ra is not None and rb is not None:
        adj[ra].add(rb); adj[rb].add(ra)
        print('open connection', rooms[ra]['type'], rooms[ra]['unit'], '<->', rooms[rb]['type'], rooms[rb]['unit'])

PUBLIC = {'living', 'dining', 'corridor'}
print('=== connectivity & circulation ===')
for u in range(4):
    idxs = [i for i, r in enumerate(rooms) if r['unit'] == u]
    # entrance
    ents = [(dr, a, b) for dr, a, b in door_info if dr['kind'] == 'entrance' and (a in idxs or b in idxs)]
    if len(ents) != 1:
        print(f'  !! unit {u} entrance count {len(ents)}')
    dr, a, b = ents[0]
    inside = a if a in idxs else b
    outside = b if a in idxs else a
    if outside is None:
        print(f'unit {u}: entrance into {rooms[inside]["type"]}; outside=staircase/core')
    else:
        oroom = rooms[outside]
        print(f'unit {u}: entrance into {rooms[inside]["type"]}; outside={oroom["type"]} unit={oroom["unit"]}')
    if rooms[inside]['type'] not in PUBLIC:
        print('  !! entrance not into public room')
    # connected component
    seen = {inside}; stack = [inside]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y in idxs and y not in seen:
                seen.add(y); stack.append(y)
    if seen != set(idxs):
        print('  !! unit not connected', [rooms[i]['type'] for i in set(idxs)-seen])
    # public-only reachability
    pubseen = {inside}; stack = [inside]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y in idxs and y not in pubseen and rooms[y]['type'] in PUBLIC:
                pubseen.add(y); stack.append(y)
    baths_public = [i for i in idxs if rooms[i]['type'] == 'bathroom' and i in pubseen]
    for i in idxs:
        t = rooms[i]['type']
        if t in ('balcony', 'storeroom'): continue
        if i in pubseen: continue
        nbrs = [j for j in adj[i] if j in idxs]
        if any(j in pubseen for j in nbrs): continue
        if t == 'bathroom' and baths_public:
            if all(rooms[j]['type'] in ('bedroom', 'bathroom') for j in nbrs):
                continue
        print(f'  !! unit {u} {t} not reached through public rooms')
    # bedroom entry rule 26
    for i in idxs:
        if rooms[i]['type'] != 'bedroom': continue
        for j in adj[i]:
            if j not in idxs: continue
            tj = rooms[j]['type']
            if tj in PUBLIC: continue
            if tj in ('bathroom', 'storeroom'):
                # must be reached only through this bedroom
                others = [k for k in adj[j] if k in idxs and k != i]
                if not others: continue
            if tj == 'balcony': continue
            print(f'  !! unit {u} bedroom door to {tj}')

print('=== bathroom door vs entrance (rule 31) ===')
for u in range(4):
    idxs = [i for i, r in enumerate(rooms) if r['unit'] == u]
    ent = [(dr, a, b) for dr, a, b in door_info if dr['kind'] == 'entrance' and (a in idxs or b in idxs)][0]
    edr = ent[0]; ept = np.array(edr['at']); wd = wall_dir(edr['at'])
    edv = wd[1]
    inside = ent[1] if ent[1] in idxs else ent[2]
    # inward normal: toward inside room centroid
    nrm = np.array([-edv[1], edv[0]])
    cen = np.array(rooms[inside]['poly'].centroid.coords[0])
    if (cen-ept)@nrm < 0: nrm = -nrm
    for dr, a, b in door_info:
        if dr['kind'] != 'room': continue
        if a not in idxs and b not in idxs: continue
        bi = a if rooms[a]['type'] == 'bathroom' else (b if rooms[b]['type'] == 'bathroom' else None)
        if bi is None: continue
        bp = np.array(dr['at'])
        rel = bp-ept
        fwd = rel@nrm
        side = abs(rel@edv)
        if 0 < fwd < 2.0 and side < (edr['width']/2+0.3):
            bwd = wall_dir(dr['at'])[1]
            ang = abs(math.degrees(math.atan2(bwd[0]*edv[1]-bwd[1]*edv[0], bwd@edv))) % 180
            if ang < 20 or ang > 160:
                print(f'  !! unit {u} bath door faces entrance fwd={fwd:.2f} side={side:.2f} ang={ang:.0f}')
print('done')
