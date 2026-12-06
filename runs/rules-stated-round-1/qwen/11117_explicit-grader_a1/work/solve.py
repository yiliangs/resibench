import json
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from build import L, world_poly, interior, data

def gross(rects):
    return unary_union([world_poly(L(*r)) for r in rects]).intersection(interior).area

def nets(x0, m, x5):
    g0 = gross([(0.0, 0.0, x0, 8.2)])
    g1 = gross([(0.0, 9.64, 13.51, 15.33), (13.51, 11.40, 14.34, 15.33)])
    g2 = gross([(x0, 0.0, 19.15, 8.2), (19.15, 0.0, m, 15.33)])
    g3 = gross([(41.83, 9.60, 55.72, 15.33), (40.95, 11.58, 41.83, 15.33)])
    g4 = gross([(m, 0.0, 36.22, 15.33), (36.22, 0.0, x5, 8.2)])
    g5 = gross([(x5, 0.0, 55.72, 8.2)])
    return [g0-13, g1-8, g2-13, g3-8, g4-13, g5-13]

targets = [114, 68, 111, 68, 114, 111]
best = None
for x0 in np.arange(16.0, 19.0, 0.1):
    for m in np.arange(26.5, 29.5, 0.1):
        for x5 in np.arange(37.5, 40.5, 0.1):
            n = nets(x0, m, x5)
            ok = all(abs(n[i]-targets[i]) <= 0.085*targets[i] for i in range(6))
            if ok:
                score = max(abs(n[i]-targets[i])/targets[i] for i in range(6))
                if best is None or score < best[0]:
                    best = (score, x0, m, x5, n)
print(best)
if best:
    s, x0, m, x5, n = best
    print('x0=%.2f m=%.2f x5=%.2f' % (x0, m, x5))
    for i in range(6):
        print(i, round(n[i],1), targets[i], round(100*(n[i]-targets[i])/targets[i],1))
