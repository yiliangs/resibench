import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
PHI = json.load(open('/home/agent/work/transform.json'))['PHI']

def topoly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

def to_local(g):
    return affinity.rotate(g, PHI, origin=(0, 0))

def to_world(g):
    return affinity.rotate(g, -PHI, origin=(0, 0))

def L(g):
    return to_local(g)

outline = Polygon(inp['outline'])
cores = [topoly(c['polygon']) for c in inp['cores']]
Loutline = L(outline)
Lcores = [L(c) for c in cores]

if __name__ == '__main__':
    def show(name, g):
        print(name)
        print('  ext', [[round(x,2), round(y,2)] for x, y in g.exterior.coords])
        for h in g.interiors:
            print('  hole', [[round(x,2), round(y,2)] for x, y in h.coords])
    show('outline', Loutline)
    for i, c in enumerate(Lcores):
        show('core%d %s' % (i, inp['cores'][i]['type']), c)
