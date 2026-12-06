import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'plate', data['plate_area'])

# band frame
O = (0.0, 8.6)
dx, dy = 14.9 - 0.0, 19.9 - 8.6
L = math.hypot(dx, dy)
u = (dx / L, dy / L)
n = (u[1], -u[0])

def st(p):
    vx, vy = p[0] - O[0], p[1] - O[1]
    return (vx * u[0] + vy * u[1], vx * n[0] + vy * n[1])

def xy(s, t):
    return (O[0] + s * u[0] + t * n[0], O[1] + s * u[1] + t * n[1])

print('u', u, 'n', n)
print('--- outline vertices in (s,t) ---')
for p in data['outline']:
    s, t = st(p)
    print(f'{p[0]:6.2f},{p[1]:6.2f}  ->  s={s:7.3f} t={t:7.3f}')
print('--- cores ---')
for c in data['cores']:
    print(c['type'], [tuple(round(v, 3) for v in st(p)) for p in c['polygon']])
    print('  area', Polygon(c['polygon']).area)

for f in (0.2, 0.25, 0.3):
    inner = outline.buffer(-f, join_style=2)
    print('facade', f, 'inner area', inner.area, 'band', outline.area - inner.area)
