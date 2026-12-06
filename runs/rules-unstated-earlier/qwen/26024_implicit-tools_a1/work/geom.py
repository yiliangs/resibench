import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize

DATA = json.load(open('/home/agent/work/input.json'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

OUT = poly(DATA['outline'])
CORES = [poly(c['polygon']) for c in DATA['cores']]

def edges(p):
    c = list(p.exterior.coords)
    out = []
    for a, b in zip(c[:-1], c[1:]):
        d = np.array(b) - np.array(a)
        L = np.linalg.norm(d)
        if L < 1e-9:
            continue
        ang = math.degrees(math.atan2(d[1], d[0])) % 180
        out.append((a, b, L, ang))
    return out

if __name__ == '__main__':
    print('outline area', OUT.area, 'bounds', OUT.bounds)
    for a, b, L, ang in edges(OUT):
        if L > 0.5:
            print(f'{a} -> {b}  len={L:6.2f} ang={ang:7.2f}')
    print('core areas', [round(c.area, 2) for c in CORES])
    for c in CORES:
        print('core bounds', c.bounds)
