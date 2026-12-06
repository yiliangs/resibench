import json
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)
cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        cores.append(Polygon(p['exterior'], p['holes']))
    else:
        cores.append(Polygon(p))
    print(c['type'], cores[-1].bounds, cores[-1].area)

facade = 0.3
band = outline.difference(outline.buffer(-facade))
print('facade band area', band.area)
print('core total', sum(c.area for c in cores))
inner = outline.buffer(-facade)
free = inner.difference(unary_union(cores))
print('inner free (no int walls)', free.area)

# zone slices of free space
def zone(y0, y1):
    return free.intersection(box(-1, y0, 20, y1)).area
for (a,b) in [(0,7.44),(7.5,10.03),(10.1,17.46),(17.46,27.46),(27.46,30.17),(30.17,37.44),(37.44,44.59),(44.59,47.1),(47.1,57.5)]:
    print(f'zone y {a}-{b}: {zone(a,b):.1f}')
print('sum targets', sum(u['net_area'] for u in data['programme']))
# perimeter
print('perimeter', outline.length)
