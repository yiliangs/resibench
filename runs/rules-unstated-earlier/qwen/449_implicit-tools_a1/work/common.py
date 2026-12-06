import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))
TH = math.atan2(1.11, 4.0)
C, S = math.cos(TH), math.sin(TH)

def to_uv(p):
    x, y = p
    return (C*x + S*y, -S*x + C*y)

def to_xy(p):
    u, v = p
    return (C*u - S*v, S*u + C*v)

OUT = Polygon(INP['outline'])
OUT_UV = Polygon([to_uv(p) for p in INP['outline']])
CORES = [Polygon(c['polygon']) for c in INP['cores']]
CORES_UV = [Polygon([to_uv(p) for p in c['polygon']]) for c in INP['cores']]

if __name__ == '__main__':
    print('theta deg', math.degrees(TH))
    print('outline uv bbox', OUT_UV.bounds)
    print('outline uv verts:')
    for p in OUT_UV.exterior.coords:
        print('  (%.2f, %.2f)' % p)
    for t, c in zip(INP['cores'], CORES_UV):
        print(t['type'], 'area %.2f' % c.area, 'bbox', tuple(round(b,2) for b in c.bounds))
        print('   ', [(round(a,2), round(b,2)) for a,b in c.exterior.coords])
    print('plate area', OUT.area, 'cores total', sum(c.area for c in CORES))
