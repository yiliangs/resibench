import json
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
import numpy as np
from geom import to_xy, to_ab, outline, cores, DATA

FACADE = 0.2

def facade_band(f=FACADE):
    return outline.difference(outline.buffer(-f))

def build_rooms(walls, labels, f=FACADE):
    """walls: list of dict(path=[(x,y)..], thickness). labels: list of dict(at=(x,y),type,unit).
    Returns list of (polygon, label_or_None)."""
    obs = [facade_band(f)]
    zero_lines = []
    for t, g in cores:
        obs.append(g)
    for w in walls:
        pts = w['path']; t = w['thickness']
        ls = LineString(pts)
        if t > 0:
            obs.append(ls.buffer(t/2, cap_style=2, join_style=2))
        else:
            zero_lines.append(ls)
    obstacles = unary_union(obs)
    free = outline.difference(obstacles)
    polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    # split by zero-thickness lines
    if zero_lines:
        zl = unary_union(zero_lines)
        newpolys = []
        for p in polys:
            # polygonize using boundary + zero lines clipped to poly
            lines = unary_union([p.boundary, zl.intersection(p)])
            cand = list(polygonize(lines))
            cand = [c for c in cand if p.covers(c.representative_point())]
            if cand:
                newpolys.extend(cand)
            else:
                newpolys.append(p)
        polys = newpolys
    # assign labels
    res = []
    for p in polys:
        if p.area < 0.05:
            continue
        lab = None
        for L in labels:
            if p.covers(Point(L['at'])):
                lab = L; break
        res.append((p, lab))
    return res

def report(walls, labels, f=FACADE):
    rooms = build_rooms(walls, labels, f)
    prog = {p['unit_index']: p for p in DATA['programme']}
    sums = {}
    unlabelled = 0.0
    print('--- rooms ---')
    for p, lab in rooms:
        if lab is None:
            unlabelled += p.area
            continue
        u = lab.get('unit')
        key = u if u is not None else 'public'
        sums.setdefault(key, []).append((lab['type'], p.area))
    for u in sorted([k for k in sums if k != 'public']):
        tot = sum(a for _, a in sums[u])
        tgt = prog[u]['net_area']
        print(f'unit {u}: net={tot:6.2f} target={tgt:3d} diff={tot-tgt:+5.2f} ({100*(tot-tgt)/tgt:+4.1f}%)  ' +
              ' '.join(f'{t}:{a:.1f}' for t, a in sums[u]))
    if 'public' in sums:
        print('public corridor:', round(sum(a for _, a in sums['public']), 2))
    print('unlabelled/unused:', round(unlabelled, 2))
    return rooms
