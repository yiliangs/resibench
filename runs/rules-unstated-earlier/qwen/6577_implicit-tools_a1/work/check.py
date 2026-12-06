import json, math
import numpy as np
from shapely.geometry import Polygon, box, Point, LineString, MultiLineString
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
import design as D

ol = D.ol
inner = D.inner
core_union = D.core_union
facade_band = ol.difference(inner)

def wall_band(path, t):
    ls = LineString(path)
    if t <= 0:
        return ls
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def build_faces(walls):
    solids = [facade_band, core_union]
    zero_lines = []
    for w in walls:
        t = w['thickness']
        if t <= 0:
            zero_lines.append(LineString(w['path']))
        else:
            solids.append(wall_band(w['path'], t))
    solid = unary_union(solids)
    free = ol.difference(solid)
    # split by zero-thickness lines
    if zero_lines:
        zl = unary_union(zero_lines)
        # polygonize free boundaries + zero lines
        rings = unary_union([free.boundary, zl])
        polys = list(polygonize(rings))
        faces = [p for p in polys if ol.contains(p.representative_point())]
    else:
        faces = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    return faces

def label_faces(faces, labels):
    out = []
    for f in faces:
        lab = None
        for L in labels:
            if f.contains(Point(L['at'])):
                lab = L; break
        out.append((f, lab))
    return out

def door_gap(walls, door):
    p = np.array(door['at']); wdt = door['width']
    best = None; bestd = 1e9
    for w in walls:
        ls = LineString(w['path'])
        d = ls.distance(Point(p))
        if d < bestd:
            bestd = d; best = w
    w = best
    # find segment containing projection
    pts = w['path']
    proj = LineString(pts).project(Point(p))
    # local direction at proj
    ls = LineString(pts)
    pa = ls.interpolate(max(0, proj-0.01)); pb = ls.interpolate(min(ls.length, proj+0.01))
    dirv = np.array([pb.x-pa.x, pb.y-pa.y]); dirv /= np.linalg.norm(dirv)
    norv = np.array([-dirv[1], dirv[0]])
    t = max(w['thickness'], 0.02)
    c = np.array([ls.interpolate(proj).x, ls.interpolate(proj).y])
    h = wdt/2; ht = t/2 + 0.02
    corners = [c - h*dirv - ht*norv, c + h*dirv - ht*norv, c + h*dirv + ht*norv, c - h*dirv + ht*norv]
    return Polygon(corners), w

def check(walls, labels, doors, verbose=True):
    faces = build_faces(walls)
    lf = label_faces(faces, labels)
    areas = {}
    unlabeled = []
    for f, lab in lf:
        if lab is None:
            if f.area > 0.3: unlabeled.append(round(f.area,2))
            continue
        key = (lab.get('unit'), lab['type'])
        areas.setdefault(lab.get('unit'), []).append((lab['type'], round(f.area,2), f))
    # connectivity via doors
    face_idx = {id(f): i for i,(f,_) in enumerate(lf)}
    adj = {i:set() for i in range(len(lf))}
    for dr in doors:
        gap, w = door_gap(walls, dr)
        touch = [i for i,(f,_) in enumerate(lf) if f.intersects(gap) and f.area>0.05]
        for a in touch:
            for b in touch:
                if a!=b: adj[a].add(b)
    # open-plan: faces separated by a zero-thickness wall are connected
    for w in walls:
        if w['thickness'] <= 0:
            zb = LineString(w['path']).buffer(0.03)
            touch = [i for i,(f,_) in enumerate(lf) if f.intersects(zb) and f.area>0.05]
            for a in touch:
                for b in touch:
                    if a!=b: adj[a].add(b)
    # report
    report = {}
    for unit in sorted([u for u in areas if u is not None]):
        rooms = areas[unit]
        net = sum(a for _,a,_ in rooms)
        report[unit] = {'net': round(net,2), 'rooms': [(t,a) for t,a,_ in rooms]}
    if verbose:
        for unit in sorted(report):
            r = report[unit]
            print(f"unit {unit}: net {r['net']} (target {D.targets[unit]})  rooms {r['rooms']}")
        if None in areas:
            print('public:', [(t,a) for t,a,_ in areas[None]])
        print('unlabeled faces >0.3:', unlabeled)
    return report, lf, adj, faces

if __name__ == '__main__':
    import layout_local as LL
    check(LL.walls, LL.labels, LL.doors)
