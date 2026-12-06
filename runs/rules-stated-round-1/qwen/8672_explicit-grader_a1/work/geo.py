import math, json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

INPUT = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(INPUT['outline'])

# strip direction from bottom edge
c = 0.98496
sn = -0.17283
def st(x, y):
    return (c*x + sn*y, -sn*x + c*y)
def xy(s, t):
    return (c*s - sn*t, sn*s + c*t)

def poly_st(pts):
    return [st(x, y) for x, y in pts]

if __name__ == '__main__':
    print('outline area', OUT.area)
    ss = [st(x, y) for x, y in INPUT['outline']]
    print('s range', min(p[0] for p in ss), max(p[0] for p in ss))
    print('t range', min(p[1] for p in ss), max(p[1] for p in ss))
    for core in INPUT['cores']:
        pts = core['polygon']
        if isinstance(pts, dict):
            pts = pts['exterior']
        q = poly_st(pts)
        s0 = min(p[0] for p in q); s1 = max(p[0] for p in q)
        t0 = min(p[1] for p in q); t1 = max(p[1] for p in q)
        print(core['type'], 's[%.2f,%.2f] t[%.2f,%.2f]' % (s0, s1, t0, t1))
