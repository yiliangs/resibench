import math
from shapely.geometry import Polygon, LineString, Point
from geo import *

svg(None, '/home/agent/work/base.svg')

simp = OUTLINE.simplify(0.35, preserve_topology=True)
print('simplified outline verts:')
coords = list(simp.exterior.coords)[:-1]
for i, (x, y) in enumerate(coords):
    x2, y2 = coords[(i+1) % len(coords)]
    L = math.hypot(x2-x, y2-y)
    ang = math.degrees(math.atan2(y2-y, x2-x))
    if L > 2:
        print(f'({x:.2f},{y:.2f})->({x2:.2f},{y2:.2f}) len {L:.2f} ang {ang:.1f}')
print('area', OUTLINE.area, 'simp area', simp.area)
print('interior area f=0.3:', interior(0.3).area)
for c, t in zip(CORES, CORE_TYPES):
    print(t, 'area', round(c.area,2), 'bounds', [round(v,2) for v in c.bounds])
