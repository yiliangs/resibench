import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])

# uv frame: u = x + 0.13 y ; v = y - 0.118 x
def uv(x, y):
    return (x + 0.13*y, y - 0.118*x)
def xy(u, v):
    y = (v + 0.118*u)/1.01534
    x = u - 0.13*y
    return (x, y)

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

if __name__ == '__main__':
    print('plate', OUT.area)
    print('outline uv:')
    for x, y in DATA['outline']:
        u, v = uv(x, y)
        print(f'  ({x},{y}) -> u={u:.2f} v={v:.2f}')
    for c, p in zip(DATA['cores'], CORES):
        print(c['type'], 'area', round(p.area,2))
        pp = p.exterior.coords if hasattr(p,'exterior') else p
        print('  uv:', [(round(uv(x,y)[0],2), round(uv(x,y)[1],2)) for x,y in pp])
