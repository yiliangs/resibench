import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

INPUT = json.load(open('/home/agent/work/input.json'))
outline = Polygon(INPUT['outline'])

# band frame: origin O, axis d (slope -0.291), normal n
O = (18.33, 12.33)
th = math.atan(-0.291)
d = (math.cos(th), math.sin(th))
n = (-math.sin(th), math.cos(th))

def to_frame(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*d[0]+y*d[1], x*n[0]+y*n[1])

def to_world(p):
    s, t = p
    return (O[0]+s*d[0]+t*n[0], O[1]+s*d[1]+t*n[1])

if __name__ == '__main__':
    print('plate area', outline.area)
    print('perimeter', outline.length)
    print('--- outline in frame (s,t) ---')
    for p in INPUT['outline']:
        s,t = to_frame(p)
        print(f'{s:8.2f} {t:8.2f}   ({p[0]},{p[1]})')
    print('--- cores in frame ---')
    for c in INPUT['cores']:
        print(c['type'])
        for p in c['polygon']:
            s,t = to_frame(p)
            print(f'  {s:8.2f} {t:8.2f}')
        print('  area', Polygon(c['polygon']).area)
