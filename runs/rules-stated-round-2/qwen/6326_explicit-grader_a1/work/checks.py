from build import *
import numpy as np
from shapely.geometry import Point, LineString
from shapely.ops import unary_union

def analyze(plan):
    faces, inner, wallunion = build_faces(plan)
    res = assign(plan, faces)
    # map face id -> index
    idx = {id(f): i for i, f in enumerate(faces)}
    n = len(faces)
    adj = [set() for _ in range(n)]
    # zero-thickness open boundaries
    for pts, th in plan.walls:
        if th > 0: continue
        ls = LineString(pts)
        touch = [i for i, f in enumerate(faces) if f.distance(ls) < 0.06 and f.boundary.intersection(ls.buffer(0.06)).length > 0.7]
        for a in range(len(touch)):
            for b in range(a+1, len(touch)):
                adj[touch[a]].add(touch[b]); adj[touch[b]].add(touch[a])
    # doors
    door_links = []
    for s, t, w, kind in plan.doors:
        p = Point(s, t)
        near = sorted(range(n), key=lambda i: faces[i].distance(p))[:2]
        if len(near) == 2 and faces[near[0]].distance(p) < 0.3 and faces[near[1]].distance(p) < 0.3:
            adj[near[0]].add(near[1]); adj[near[1]].add(near[0])
            door_links.append((near[0], near[1], kind))
    # label per face
    lab = {}
    for unit, typ, f in res:
        lab[idx[id(f)]] = (unit, typ)
    # connectivity per unit
    print('--- connectivity ---')
    for unit in sorted(set(u for u, t, f in res if u is not None)):
        ids = [i for i, (u, t) in lab.items() if u == unit]
        if not ids: continue
        seen = {ids[0]}; stack = [ids[0]]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y in ids and y not in seen:
                    seen.add(y); stack.append(y)
        cut = [lab[i][1] for i in ids if i not in seen]
        if cut: print(f'u{unit} DISCONNECTED: {cut}')
    # entrance rooms
    print('--- entrances ---')
    for s, t, w, kind in plan.doors:
        if kind != 'entrance': continue
        p = Point(s, t)
        near = sorted(range(n), key=lambda i: faces[i].distance(p))[:2]
        sides = [lab.get(i) for i in near]
        print(f'  entrance at {s:.2f},{t:.2f}: {sides}')
    # unused
    used = set(idx[id(f)] for u, t, f in res)
    unused = sum(f.area for i, f in enumerate(faces) if i not in used)
    print('unused face area', round(unused, 2))
    for i, f in enumerate(faces):
        if i not in used and f.area > 0.3:
            c = f.representative_point()
            print(f'  unlabelled {f.area:.2f} at s,t={c.x:.2f},{c.y:.2f}')
    return res, faces, lab, adj
