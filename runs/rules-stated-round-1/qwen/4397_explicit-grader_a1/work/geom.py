import json, math
from shapely.geometry import Polygon, MultiPolygon, box
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

outline = poly(DATA['outline'])
cores = [poly(c['polygon']) for c in DATA['cores']]

# main direction ~80.85 deg; rotate so it becomes 90 deg
ANG = 9.15
def rot(g):
    return affinity.rotate(g, ANG, origin=(0, 0))

O = rot(outline)
C = [rot(c) for c in cores]

if __name__ == '__main__':
    print('outline bounds rotated:', [round(v,2) for v in O.bounds])
    print('area', O.area)
    print('rotated outline vertices:')
    for x, y in O.exterior.coords:
        print(f'  ({x:.2f}, {y:.2f})')
    for i, c in enumerate(C):
        print('core', i, DATA['cores'][i]['type'], [round(v,2) for v in c.bounds])
    # width profile: for v in steps, intersection length with horizontal line
    from shapely.geometry import LineString
    minx, miny, maxx, maxy = O.bounds
    for v in range(0, 54, 1):
        line = LineString([(minx-1, v), (maxx+1, v)])
        inter = O.intersection(line)
        if inter.is_empty:
            print(v, 'empty'); continue
        segs = []
        if inter.geom_type == 'MultiLineString':
            for g in inter.geoms:
                xs = [p[0] for p in g.coords]
                segs.append((round(min(xs),2), round(max(xs),2)))
        else:
            xs = [p[0] for p in inter.coords]
            segs.append((round(min(xs),2), round(max(xs),2)))
        print(v, segs)
