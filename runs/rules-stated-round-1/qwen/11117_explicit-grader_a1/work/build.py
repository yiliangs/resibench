import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from local import to_local, to_world, eu, ev, origin

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
F = 0.40  # facade
interior = outline.buffer(-F, join_style=2)

cores = []
for c in data['cores']:
    poly = Polygon(c['polygon'])
    cores.append((c['type'], poly))
core_union = unary_union([p for _, p in cores])

def L(u0, v0, u1, v1):
    """rectangle in local coords -> world polygon (list of [x,y])"""
    pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    return [to_world(u, v) for u, v in pts]

def lpoly(pts_local):
    return [to_world(u, v) for u, v in pts_local]

def world_poly(pts):
    return Polygon(pts)

def net_estimate(poly_world, shared_edges, core_edges):
    """poly_world: centreline polygon (world). shared_edges: list of (LineString world, thickness).
    core_edges: list of LineString world (full thickness lost)."""
    p = world_poly(poly_world).intersection(interior)
    a = p.area
    for ls, t in shared_edges:
        a -= ls.intersection(p).length * t / 2.0
    for ls in core_edges:
        a -= ls.intersection(p).length * 0.2
    return a

if __name__ == '__main__':
    print('interior area', interior.area)
    print('core union area', core_union.area)
    # unit boundary gross areas (local rectangles approx)
    units = {
        0: [(0.0, 0.0, 17.3, 8.2)],
        1: [(0.0, 8.2, 6.0, 9.64), (0.0, 9.64, 13.51, 15.33), (13.51, 11.40, 14.34, 15.33)],
        2: [(17.3, 0.0, 19.15, 8.2), (19.15, 0.0, 27.6, 15.33)],
        3: [(41.83, 9.60, 55.72, 15.33), (40.95, 11.58, 41.83, 15.33)],
        4: [(27.6, 0.0, 36.22, 15.33), (36.22, 0.0, 38.8, 8.2)],
        5: [(38.8, 0.0, 55.72, 8.2), (49.7, 8.2, 55.72, 9.60)],
    }
    for ui, rects in units.items():
        polys = [world_poly(L(*r)) for r in rects]
        g = unary_union(polys)
        net = g.intersection(interior).area
        print('unit', ui, 'gross', round(g.area,1), 'net(no int walls)', round(net,1), 'target', data['programme'][ui]['net_area'])
