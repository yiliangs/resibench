import json
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
def poly(p):
    if isinstance(p, dict): return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
outline = poly(inp['outline'])
core = unary_union([poly(c['polygon']) for c in inp['cores']])
inner = outline.buffer(-0.3).difference(core)

def area(y0, y1, x0=-1, x1=20):
    return inner.intersection(box(x0, y0, x1, y1)).area

print('south cap y0-8.2:', round(area(0, 8.2), 2))
for y in [8.2, 10, 12, 14, 15, 16, 17, 18, 20, 22, 23.8]:
    pass
splits = [8.2, 12, 14, 15, 16, 17, 18, 19, 20, 23.8]
prev = 8.2
for y in splits[1:]:
    print(f'west band y {prev}-{y}:', round(area(prev, y, -1, 14.4), 2), '(x<14.4)')
    prev = y
print('west band y8.2-23.8 full (x<core):', round(area(8.2, 23.8), 2))
print('pocket y23.8-27.9 x<6:', round(area(23.8, 27.9, -1, 5.9), 2))
print('upper west y27.9-35.3 x<12.4:', round(area(27.9, 35.3, -1, 12.4), 2))
print('upper west y27.9-35.3 full:', round(area(27.9, 35.3), 2))
print('north cap y35.3-44.3:', round(area(35.3, 44.3), 2))
print('north cap y36-44.3:', round(area(36, 44.3), 2))
print('total inner', round(inner.area, 2))
# core boundary faces for reference
st = inp['cores'][0]['polygon']
print('stair exterior pts:')
for p in st['exterior']: print(p)
