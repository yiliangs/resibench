import json
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
interior = outline.buffer(-0.3, join_style=2)
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])
free = interior.difference(cores)

def a(y0, y1, x0=-1, x1=20):
    return free.intersection(box(x0, y0, x1, y1)).area

print('south-east x>8 y<10.14:', round(a(-1, 10.14, 8.0), 2))
print('south-west x<8 y<10.14:', round(a(-1, 10.14, -1, 8.0), 2))
print('south-east x>8.97 y<10.14:', round(a(-1, 10.14, 8.97), 2))
print('south-west x<8.97 y<10.14:', round(a(-1, 10.14, -1, 8.97), 2))
for y in [16.0, 16.5, 17.0, 17.5, 18.0]:
    print(f'mid 12.59..{y}:', round(a(12.59, y), 2), f'  mid {y}..27.12:', round(a(y, 27.12), 2))
print('west of N stair x<7.42:', round(a(27.12, 29.55, -1, 7.42), 2))
print('north:', round(a(29.55, 40), 2))
print('mid x<7.42:', round(a(12.59, 27.12, -1, 7.42), 2))
print('mid x>7.42:', round(a(12.59, 27.12, 7.42), 2))
# free area west of x=7.42 between stairs
print('west strip 12.59..27.12 x<6:', round(a(12.59, 27.12, -1, 6.0), 2))
