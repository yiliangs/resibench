import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUT = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

# frame from staircase long axis: (27.97,13.2)->(31.51,17.07)
dx, dy = 31.51-27.97, 17.07-13.2
L = math.hypot(dx, dy)
UB = (dx/L, dy/L)          # b axis (across building depth)
VA = (-UB[1], UB[0])       # a axis (along building length)

def to_ab(p):
    return (p[0]*VA[0]+p[1]*VA[1], p[0]*UB[0]+p[1]*UB[1])

def to_xy(a, b):
    return (a*VA[0]+b*UB[0], a*VA[1]+b*UB[1])

if __name__ == '__main__':
    print('UB', UB, 'VA', VA)
    print('outline ab:')
    for p in DATA['outline']:
        a, b = to_ab(p)
        print(f'  ({p[0]:6.2f},{p[1]:6.2f}) -> a={a:7.3f} b={b:7.3f}')
    for i, c in enumerate(CORES):
        print('core', i, 'area', c.area)
        for p in c.exterior.coords:
            a, b = to_ab(p)
            print(f'   a={a:7.3f} b={b:7.3f}')
    print('plate area', OUT.area)
