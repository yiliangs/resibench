import json, math
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

INPUT = json.loads(open('/home/agent/work/input.json').read())
outline = Polygon(INPUT['outline'])
cores = [Polygon(c['polygon']) if isinstance(c['polygon'], list) else Polygon(c['polygon']['exterior'], c['polygon']['holes']) for c in INPUT['cores']]

TH = math.radians(37.0)
C, S = math.cos(TH), math.sin(TH)
TX, TY = 10.18, -0.22

def to_world(u, v):
    return (u*C - v*S + TX, u*S + v*C + TY)

def to_design(x, y):
    dx, dy = x - TX, y - TY
    return (dx*C + dy*S, -dx*S + dy*C)

def poly_design(p):
    return Polygon([to_design(x, y) for x, y in p.exterior.coords])

if __name__ == '__main__':
    od = poly_design(outline)
    print('outline design bounds:', [round(v,2) for v in od.bounds], 'area', round(od.area,2))
    for c, cd in zip(INPUT['cores'], [poly_design(p) for p in cores]):
        print(c['type'], 'bounds', [round(v,2) for v in cd.bounds], 'area', round(cd.area,2))
    # sample outline vertices in design coords
    print('outline verts (design):')
    for x, y in INPUT['outline']:
        u, v = to_design(x, y)
        print(f'  ({u:6.2f}, {v:6.2f})')
