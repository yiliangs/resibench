import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))

# rectified frame: v along long axis (up-left), w across (right-up)
dx, dy = 3.38-9.83, 22.05-7.34
L = math.hypot(dx, dy)
VX, VY = dx/L, dy/L
WX, WY = VY, -VX

def to_ts(p):
    x, y = p
    return (x*WX + y*WY, x*VX + y*VY)

def to_xy(p):
    t, s = p
    return (t*WX + s*VX, t*WY + s*VY)

outline = Polygon([to_ts(p) for p in DATA['outline']])
cores = [Polygon([to_ts(p) for p in c['polygon']]) for c in DATA['cores']]

if __name__ == '__main__':
    print('v', VX, VY, 'w', WX, WY)
    print('plate area', outline.area, DATA['plate_area'])
    print('bounds', outline.bounds)
    print('outline ts:')
    for p in DATA['outline']:
        t, s = to_ts(p)
        print('  %6.2f %6.2f   <- %s' % (t, s, p))
    for c, poly in zip(DATA['cores'], cores):
        print(c['type'], 'area %.2f' % poly.area, 'bounds', tuple(round(v,2) for v in poly.bounds))
        print('   ', [(round(t,2), round(s,2)) for t, s in poly.exterior.coords])
