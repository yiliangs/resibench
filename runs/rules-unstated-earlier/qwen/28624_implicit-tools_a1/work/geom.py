import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiPolygon, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) for c in DATA['cores']]

def frame(deg):
    t = math.radians(deg)
    R = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
    return R

if __name__ == '__main__':
    print('plate area', OUT.area, 'bbox', OUT.bounds)
    for c, k in zip(CORES, DATA['cores']):
        print(k['type'], round(c.area, 3), c.bounds)
    print('core total', sum(c.area for c in CORES))
    pts = np.array(DATA['outline'])
    # edge directions
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        d = b - a
        L = np.hypot(*d)
        if L > 0.5:
            print(i, a, b, round(L, 2), round(math.degrees(math.atan2(d[1], d[0])) % 180, 2))
