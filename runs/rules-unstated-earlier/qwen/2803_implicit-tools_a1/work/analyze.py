import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
import numpy as np

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
print('outline area', outline.area, 'bounds', outline.bounds)
cores = []
for c in inp['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    cores.append((c['type'], poly))
    print(c['type'], 'area', round(poly.area,2), 'bounds', tuple(round(v,2) for v in poly.bounds), 'valid', poly.is_valid)

facade = 0.3
inner = outline.buffer(-facade, join_style=2)
print('inner area', inner.area)
core_union = unary_union([p for _,p in cores])
usable = inner.difference(core_union)
print('usable area', usable.area, 'parts', len(usable.geoms) if usable.geom_type=='MultiPolygon' else 1)

# ASCII map
xmin,ymin,xmax,ymax = outline.bounds
res = 0.4
cols = int((xmax-xmin)/res)+1
rows = int((ymax-ymin)/res)+1
grid = []
for r in range(rows-1, -1, -1):
    y = ymin + (r+0.5)*res
    line = ''
    for c in range(cols):
        x = xmin + (c+0.5)*res
        pt = Point(x,y)
        ch = ' '
        if not outline.contains(pt): ch = '.'
        elif not inner.contains(pt): ch = '#'
        else:
            ch = ' '
            for t,p in cores:
                if p.contains(pt):
                    ch = 'S' if t=='staircase' else ('E' if t=='elevator' else 's')
                    break
        line += ch
    grid.append(line)
print('\n'.join(grid))
print('x from', xmin, 'to', xmax, 'res', res)
