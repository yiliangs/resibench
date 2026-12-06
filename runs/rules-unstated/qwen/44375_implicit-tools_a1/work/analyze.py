import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/prompt.md'.replace('prompt.md','input.json'))) if False else None
# extract json from prompt.md
txt = open('/home/agent/work/prompt.md').read()
start = txt.index('{"floor_id"')
end = txt.index('\n', start)
inp = json.loads(txt[start:end])
json.dump(inp, open('/home/agent/work/input.json','w'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

outline = poly(inp['outline'])
print('outline area', outline.area, 'valid', outline.is_valid)
cores = [poly(c['polygon']) for c in inp['cores']]
for c, g in zip(inp['cores'], cores):
    print(c['type'], 'area', g.area, 'valid', g.is_valid, 'bounds', g.bounds)
core = unary_union(cores)
print('core union area', core.area)
free = outline.difference(core)
print('free area', free.area)
if free.geom_type == 'MultiPolygon':
    for i, p in enumerate(sorted(free.geoms, key=lambda q: -q.area)):
        print('free part', i, 'area', round(p.area,2), 'bounds', tuple(round(v,2) for v in p.bounds))
else:
    print('free single', free.bounds)

# facade band
fac = outline.difference(outline.buffer(-0.3))
print('facade band area', fac.area)
inner = outline.buffer(-0.3)
free_inner = inner.difference(core)
print('free inner area', free_inner.area)
if free_inner.geom_type == 'MultiPolygon':
    for i, p in enumerate(sorted(free_inner.geoms, key=lambda q: -q.area)):
        print('inner part', i, 'area', round(p.area,2), 'bounds', tuple(round(v,2) for v in p.bounds))
