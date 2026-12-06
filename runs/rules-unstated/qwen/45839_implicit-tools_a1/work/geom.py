import json, math
from shapely.geometry import Polygon, LineString, Point, shape
from shapely.ops import unary_union, polygonize
from shapely.affinity import rotate

DATA = json.load(open('/home/agent/work/input.json'))

O = (0.16, 7.11)
dx, dy = 8.17 - 0.16, 26.28 - 7.11
n = math.hypot(dx, dy)
U = (dx / n, dy / n)
V = (U[1], -U[0])


def ab2xy(a, b):
    return (O[0] + a * U[0] + b * V[0], O[1] + a * U[1] + b * V[1])


def xy2ab(x, y):
    px, py = x - O[0], y - O[1]
    return (px * U[0] + py * U[1], px * V[0] + py * V[1])


OUT = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) for c in DATA['cores']]

if __name__ == '__main__':
    print('plate area', OUT.area, DATA['plate_area'])
    print('U,V', U, V)
    print('--- outline in (a,b) ---')
    for p in DATA['outline']:
        a, b = xy2ab(*p)
        print(f'{p[0]:6.2f} {p[1]:6.2f}   ->  {a:7.3f} {b:7.3f}')
    print('--- cores in (a,b) ---')
    for c in DATA['cores']:
        print(c['type'], 'area', Polygon(c['polygon']).area)
        for p in c['polygon']:
            a, b = xy2ab(*p)
            print(f'   {a:7.3f} {b:7.3f}')
