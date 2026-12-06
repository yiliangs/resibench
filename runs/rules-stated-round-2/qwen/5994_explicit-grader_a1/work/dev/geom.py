import json, math
from shapely.geometry import Polygon, shape, LineString, Point, box
from shapely.ops import unary_union

DATA = json.loads(open('/home/agent/work/dev/input.json').read())

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

outline = Polygon(DATA['outline'])
cores = [poly(c['polygon']) for c in DATA['cores']]

def edges_info(pg, minlen=1.0):
    cs = list(pg.exterior.coords)
    out = []
    for a, b in zip(cs, cs[1:]):
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        if L >= minlen:
            ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
            out.append((round(L,2), round(ang,2), a, b))
    return sorted(out, reverse=True)

if __name__ == '__main__':
    print('plate area', outline.area, 'bounds', outline.bounds)
    for c, t in zip(cores, [c['type'] for c in DATA['cores']]):
        print(t, 'area', round(c.area,2), 'bounds', tuple(round(v,2) for v in c.bounds))
    print('outline edges (len, angle, a, b):')
    for e in edges_info(outline, 2.0):
        print(e)
