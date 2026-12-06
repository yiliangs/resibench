import json, math
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
ANG = 50.54668172871069

def rot(poly):
    return affinity.rotate(poly, ANG, origin=(0, 0))

_outline = rot(Polygon(data['outline']))
minx, miny, maxx, maxy = _outline.bounds

def tr(p):
    return affinity.translate(p, -minx, -miny)

def to_orig(x, y):
    xx, yy = x + minx, y + miny
    a = math.radians(-ANG)
    return (xx*math.cos(a)-yy*math.sin(a), xx*math.sin(a)+yy*math.cos(a))

def to_frame(x, y):
    a = math.radians(ANG)
    return (x*math.cos(a)-y*math.sin(a) - minx, x*math.sin(a)+y*math.cos(a) - miny)

if __name__ == '__main__':
    O = tr(_outline)
    print('O bounds', O.bounds)
    for x, y in O.exterior.coords:
        print(f'  [{x:.2f}, {y:.2f}]')
    for i, c in enumerate(data['cores']):
        p = c['polygon']
        P = Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p)
        P = tr(rot(P))
        print(i, c['type'], [round(v, 2) for v in P.bounds], round(P.area, 2))
