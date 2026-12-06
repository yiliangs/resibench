import json
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)
interior = outline.buffer(-0.3, join_style=2)
print('interior (facade 0.3)', interior.area)
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])
print('cores area', cores.area)
free = interior.difference(cores)
print('free', free.area)
print('sum net targets', sum(p['net_area'] for p in data['programme']))

# zone areas
south = free.intersection(box(-1, -1, 20, 10.14))
mid = free.intersection(box(-1, 12.59, 20, 27.12))
north = free.intersection(box(-1, 29.55, 20, 40))
west_s = free.intersection(box(-1, 10.14, 8.97, 12.59))
west_n = free.intersection(box(-1, 27.12, 7.42, 29.55))
east_n = free.intersection(box(13.36, 27.12, 20, 29.55))
east_s = free.intersection(box(14.92, 10.14, 20, 12.59))
for name, g in [('south y<10.14', south), ('mid', mid), ('north y>29.55', north),
                ('west of S stair', west_s), ('west of N stair', west_n),
                ('east of N stair', east_n), ('east of S stair', east_s)]:
    print(name, round(g.area, 2), g.bounds)
