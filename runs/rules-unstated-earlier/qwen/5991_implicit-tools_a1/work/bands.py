import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from geom import OUTLINE, CORES, interior, rotate_frame

TH = 39.049407189133916
to_local, to_world = rotate_frame(TH)


def loc(g):
    if g.geom_type == 'Polygon':
        return Polygon(to_local(g.exterior.coords), [to_local(r.coords) for r in g.interiors])
    if g.geom_type == 'MultiPolygon':
        return unary_union([loc(p) for p in g.geoms])
    raise ValueError(g.geom_type)


IN = loc(interior(0.3))
CORE = unary_union([loc(g) for t, g in CORES])
FREE = IN.difference(CORE)
print('interior area', round(IN.area, 2), 'cores', round(CORE.area, 2), 'free', round(FREE.area, 2))

VTOP = 1.2
VBOT = -0.8
lower = FREE.intersection(box(-100, -100, 100, VBOT))
upper = FREE.intersection(box(-100, VTOP, 100, 100))
mid = FREE.intersection(box(-100, VBOT, 100, VTOP))
print('lower', round(lower.area, 2), 'upper', round(upper.area, 2), 'spine', round(mid.area, 2))
for a, b in [(8, 16), (8, 20), (8, 24), (8, 25), (8, 26), (8, 28), (24, 34), (25, 33), (28, 48.5), (33, 48.5), (34, 48.5), (36, 48.5), (26, 48.5)]:
    print(f'lower u[{a},{b}]', round(lower.intersection(box(a, -100, b, 100)).area, 2))
for a, b in [(8, 16), (8, 17), (8, 20), (8, 24), (8, 26), (8, 28), (16, 28), (20, 28), (24, 34), (26, 48.5), (28, 48.5), (34, 48.5), (39, 48.5)]:
    print(f'upper u[{a},{b}]', round(upper.intersection(box(a, -100, b, 100)).area, 2))
