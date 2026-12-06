import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import geom

OUT = geom.outline
CORES = geom.cores
STAIR, LIFT1, SHAFT, LIFT2 = CORES

def envelope(s1=2.0, s2=19.5, sW=13.9, sE=9.5, tS=18.3, tN=18.3, cw=21.0, ce=22.95):
    big = box(0, -10, 40, 40)
    u0 = OUT.intersection(box(0, -10, tS, s1)).union(OUT.intersection(box(0, s1, cw, sW)))
    u1 = OUT.intersection(box(0, s2, tN, 40)).union(OUT.intersection(box(0, sW, cw, s2)))
    u2 = OUT.intersection(box(tS, -10, 40, s1)).union(OUT.intersection(box(ce, s1, 40, sE)))
    u3 = OUT.intersection(box(tN, s2, 40, 40)).union(OUT.intersection(box(ce, sE, 40, s2)))
    corr = OUT.intersection(box(cw, s1, ce, s2))
    cb = unary_union(CORES)
    res = {}
    for name, poly in [('u0', u0), ('u1', u1), ('u2', u2), ('u3', u3), ('corr', corr)]:
        res[name] = poly.difference(cb)
    return res

if __name__ == '__main__':
    import sys
    kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    e = envelope(**kw)
    tot = 0
    for k, v in e.items():
        print(k, round(v.area, 2), tuple(round(x, 2) for x in v.bounds))
        tot += v.area
    print('sum', round(tot, 2), 'plate', round(OUT.area, 2), 'cores', round(unary_union(CORES).area, 2))
