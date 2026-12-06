import json, numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
ang = 36.03
th = np.radians(ang)
R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
_b = None

def _shift():
    global _b
    if _b is None:
        q = np.array(D['outline']) @ R.T
        _b = q.min(axis=0)
    return _b

def L(p):
    return np.round(np.array(p) @ R.T - _shift(), 4)

def W(p):
    return np.round((np.array(p) + _shift()) @ R, 2)

OUT = Polygon(L(D['outline']))
CORES = [Polygon(L(c['polygon'])) for c in D['cores']]

if __name__ == '__main__':
    for f in (0.2, 0.25, 0.3):
        inner = OUT.buffer(-f, join_style=2)
        print('facade', f, 'band', round(OUT.area - inner.area, 2), 'inner', round(inner.area, 2))
    inner = OUT.buffer(-0.3, join_style=2)
    free = inner.difference(unary_union(CORES))
    print('free interior (no cores)', round(free.area, 2))
    print('cores total', round(sum(c.area for c in CORES), 2))
    print('net target', sum(u['net_area'] for u in D['programme']))
    # column areas
    for a, b in [(0, 5.91), (5.91, 10.1), (10.1, 20.06), (20.06, 24.17), (24.17, 30.17)]:
        r = free.intersection(box(a, -1, b, 20))
        print('strip', a, b, round(r.area, 2))
    for a, b in [(0, 6.05), (6.05, 7.47), (7.47, 8.95), (8.95, 11.5), (11.5, 17.95)]:
        r = free.intersection(box(-1, a, 31, b))
        print('band', a, b, round(r.area, 2))
