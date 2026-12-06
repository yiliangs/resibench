import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, MultiLineString, box
from shapely.ops import unary_union, split, polygonize
from frame import outline_f, cores_f, to_world, to_frame, DATA

FAC = 0.3

def _extend(path, e=0.08):
    p = list(path)
    if len(p) < 2:
        return p
    def ext(a, b):
        dx, dy = a[0]-b[0], a[1]-b[1]
        L = math.hypot(dx, dy)
        if L == 0: return a
        return (a[0]+dx/L*e, a[1]+dy/L*e)
    p[0] = ext(p[0], p[1])
    p[-1] = ext(p[-1], p[-2])
    return p

def wall_poly(path, t):
    if t <= 0:
        return None
    return LineString(_extend(path)).buffer(t/2.0, cap_style=2, join_style=2)

def facade_band():
    inner = outline_f.buffer(-FAC, join_style=2)
    return outline_f.difference(inner)

def build(walls):
    pos = [w for w in walls if w[1] > 0]
    zero = [w for w in walls if w[1] <= 0]
    solids = [facade_band()] + cores_f
    for p, t in pos:
        wp = wall_poly(p, t)
        if wp is not None:
            solids.append(wp)
    solid = unary_union(solids)
    free = outline_f.difference(solid)
    comps = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    comps = [c for c in comps if c.area > 1e-6]
    faces = comps
    return comps, faces, solid

def label_faces(faces, labels):
    res = []
    for lab in labels:
        pt = Point(lab['at'])
        hit = None
        for f in faces:
            if f.covers(pt):
                hit = f; break
        res.append((lab, hit))
    return res

def unit_areas(labelled):
    areas = {}
    seen = {}
    for lab, f in labelled:
        if f is None:
            continue
        u = lab.get('unit', 'public')
        key = (u, id(f))
        if key in seen:
            continue
        seen[key] = True
        areas[u] = areas.get(u, 0) + f.area
    return areas

def door_sides(walls, door, solid):
    # find wall containing door point, get perpendicular
    pt = Point(door['at'])
    best = None
    for p, t in walls:
        if t <= 0:
            continue
        ls = LineString(p)
        if ls.distance(pt) < t/2 + 0.02:
            # project to get direction
            d = ls.project(pt)
            eps = 0.01
            a = ls.interpolate(max(0, d-eps)); b = ls.interpolate(min(ls.length, d+eps))
            dx, dy = b.x-a.x, b.y-a.y
            L = math.hypot(dx, dy)
            if L == 0: continue
            nx, ny = -dy/L, dx/L
            best = (t, nx, ny, ls.interpolate(d))
            break
    if best is None:
        return None
    t, nx, ny, pr = best
    off = t/2 + 0.06
    p1 = Point(pr.x+nx*off, pr.y+ny*off)
    p2 = Point(pr.x-nx*off, pr.y-ny*off)
    return p1, p2

def quiet_areas(walls, labels):
    comps, faces, solid = build(walls)
    labelled = label_faces(faces, labels)
    return unit_areas(labelled)

def report(walls, labels, doors, verbose=True):
    comps, faces, solid = build(walls)
    labelled = label_faces(faces, labels)
    areas = unit_areas(labelled)
    # connectivity graph over faces via doors
    def face_of(pt):
        for i, f in enumerate(faces):
            if f.covers(pt):
                return i
        return None
    adj = {i: set() for i in range(len(faces))}
    # zero walls = open connection: faces sharing a zero-line boundary connect
    for p, t in walls:
        if t > 0: continue
        ls = LineString(p)
        # find faces on both sides along the line
        for k in range(max(2, int(ls.length/0.5))):
            q = ls.interpolate((k+0.5)/max(2, int(ls.length/0.5))*ls.length)
            # normal
            d = ls.project(q); eps=0.01
            a=ls.interpolate(max(0,d-eps)); b=ls.interpolate(min(ls.length,d+eps))
            dx,dy=b.x-a.x,b.y-a.y; L=math.hypot(dx,dy)
            if L==0: continue
            nx,ny=-dy/L,dx/L
            i=face_of(Point(q.x+nx*0.03,q.y+ny*0.03)); j=face_of(Point(q.x-nx*0.03,q.y-ny*0.03))
            if i is not None and j is not None:
                adj[i].add(j); adj[j].add(i)
    for dr in doors:
        s = door_sides(walls, dr, solid)
        if s is None:
            if verbose: print('DOOR not on wall', dr)
            continue
        i = face_of(s[0]); j = face_of(s[1])
        if i is not None and j is not None:
            adj[i].add(j); adj[j].add(i)
    # map faces to labels
    face_lab = {}
    for lab, f in labelled:
        if f is None:
            if verbose: print('LABEL unmatched', lab)
            continue
        for i, ff in enumerate(faces):
            if ff is f or ff.equals(f):
                face_lab[i] = lab
    if verbose:
        print('=== unit net areas ===')
        tot = 0
        for prog in DATA['programme']:
            u = prog['unit_index']; a = areas.get(u, 0); tot += a
            print(f"unit {u}: target {prog['net_area']:6.1f}  got {a:7.2f}  diff {a-prog['net_area']:+6.2f} ({100*(a-prog['net_area'])/prog['net_area']:+5.1f}%)")
        print('public corridor area', round(areas.get('public',0),2))
        print('total net', round(tot,2), 'target', sum(p['net_area'] for p in DATA['programme']))
        print('num faces', len(faces), 'num labels', len(labels))
        unl = [i for i in range(len(faces)) if i not in face_lab]
        print('unlabeled faces', [(i, round(faces[i].area,2)) for i in unl])
    return comps, faces, labelled, areas, adj, face_lab
