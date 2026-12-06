import json, math
import numpy as np
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
d = np.array([0.62, 2.49]); d /= np.linalg.norm(d)
n = np.array([d[1], -d[0]])
p0 = np.array([5.97, 6.38])
def L(pt):
    v = np.array(pt) - p0
    return (float(v @ d), float(v @ n))
def G(u, v):
    p = p0 + u * d + v * n
    return (float(p[0]), float(p[1]))
ol = Polygon([L(p) for p in inp['outline']])
inner = ol.buffer(-0.3)
cores = []
for c in inp['cores']:
    ext = [L(p) for p in c['polygon']['exterior']]
    holes = [[L(p) for p in h] for h in c['polygon']['holes']]
    cores.append(Polygon(ext, holes))
core_union = unary_union(cores)

def ubox(u0, u1, v0, v1):
    return box(u0, v0, u1, v1)

# vestibules below the four two-unit stairs (S3 serves unit0 alone, no vestibule)
vest = {
 'S2': (13.42, 15.99, -1.38, -0.03),
 'S4': (29.93, 32.48, 1.35, 2.70),
 'S0': (46.27, 48.86, 1.35, 2.70),
 'S1': (62.79, 65.36, 4.53, 5.88),
}
vest_union = unary_union([ubox(*v) for v in vest.values()])
base = inner.difference(core_union).difference(vest_union)

# unit slab boundaries (u). boundaries inside stair ranges for two-unit stairs.
# order along u: unit0, unit4(86), unit1, unit2, unit3, unit5, unit6, unit7, unit8
cuts = [-5.6, 3.2, 14.0, 22.8, 30.6, 39.2, 47.0, 55.6, 63.9, 72.8]
order = [0, 4, 1, 2, 3, 5, 6, 7, 8]
targets = {0:60,1:61,2:60,3:60,4:86,5:60,6:60,7:61,8:60}

def region(idx):
    k = order.index(idx)
    return base.intersection(ubox(cuts[k], cuts[k+1], -10, 15))

if __name__ == '__main__':
    print('idx target  gross   net_est')
    tg = 0
    for idx in order:
        a = region(idx).area
        tg += a
        print(f'{idx:3d} {targets[idx]:5d} {a:8.2f} {a-4:8.2f}')
    print('total gross', round(tg,2), 'inner', round(inner.area,2),
          'cores', round(core_union.area,2), 'vest', round(vest_union.area,2),
          'leftover', round(inner.area-core_union.area-vest_union.area-tg,2))
