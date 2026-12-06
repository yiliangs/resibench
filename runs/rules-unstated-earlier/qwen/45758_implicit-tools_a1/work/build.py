import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from local import to_local, to_global, data

# work in local shifted frame: shift = (+3.04, -6.93)
SH = np.array([3.04, -6.93])
def L(p):  # global -> local shifted
    return to_local(p) + SH
def G(p):  # local shifted -> global
    return to_global(np.array(p) - SH)

outline = Polygon([L(p) for p in data['outline']])
cores = [Polygon([L(p) for p in c['polygon']]) for c in data['cores']]
F = 0.30
facade_band = outline.difference(outline.buffer(-F))
core_solid = unary_union(cores)

def build(walls):
    bands = [facade_band, core_solid]
    zero = []
    for w in walls:
        if w['thickness'] > 0:
            bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2))
        else:
            zero.append(LineString(w['path']))
    solid = unary_union(bands)
    free = outline.difference(solid)
    parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    # split by zero-thickness walls
    for ln in zero:
        nxt = []
        for p in parts:
            if p.intersects(ln):
                try:
                    res = split(p, ln)
                    nxt.extend([g for g in res.geoms if g.area > 1e-6])
                except Exception:
                    nxt.append(p)
            else:
                nxt.append(p)
        parts = nxt
    rooms = [p for p in parts if p.area >= 0.05]
    return rooms, solid

def report(walls, labels):
    rooms, solid = build(walls)
    out = []
    used = set()
    for lab in labels:
        pt = Point(lab['at'])
        hit = None
        for i, r in enumerate(rooms):
            if r.contains(pt):
                hit = i; break
        if hit is None:
            out.append((lab, None, 0.0)); continue
        used.add(hit)
        out.append((lab, rooms[hit], rooms[hit].area))
    print('=== labeled spaces ===')
    unit_tot = {}
    for lab, r, a in out:
        u = lab.get('unit')
        print(f"unit={u} {lab['type']:10s} area={a:6.2f}  at={lab['at']}")
        if u is not None and lab['type'] != 'balcony':
            unit_tot[u] = unit_tot.get(u, 0) + a
    print('unit net totals:', {k: round(v,2) for k,v in sorted(unit_tot.items())})
    print('targets: 0:57 1:83 2:82')
    print('=== unlabeled rooms (voids) ===')
    for i, r in enumerate(rooms):
        if i not in used:
            print(f'  void area={r.area:6.2f} centroid={np.round(r.centroid.coords[0],2)}')
    return out, rooms

if __name__ == '__main__':
    print('outline local shifted bbox', outline.bounds)
    for c, orig in zip(cores, data['cores']):
        print(orig['type'], np.round(c.bounds, 3))
