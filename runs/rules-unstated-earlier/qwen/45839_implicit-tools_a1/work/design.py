import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
core = Polygon(DATA['cores'][0]['polygon'])

p0 = (0.0, 6.74)
vx, vy = 8.17, 19.54
n = math.hypot(vx, vy); evx, evy = vx/n, vy/n
eux, euy = evy, -evx
def to_st(p):
    dx, dy = p[0]-p0[0], p[1]-p0[1]
    return (dx*evx+dy*evy, dx*eux+dy*euy)
def to_xy(s, t):
    return (p0[0]+s*evx+t*eux, p0[1]+s*evy+t*euy)

if __name__ == '__main__':
    print('outline area', round(outline.area,2))
    print('core area', round(core.area,2))
    print('core st:', [(round(a,2),round(b,2)) for a,b in (to_st(p) for p in core.exterior.coords)])
    print('outline st:', [(round(a,2),round(b,2)) for a,b in (to_st(p) for p in outline.exterior.coords)])
