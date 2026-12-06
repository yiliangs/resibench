import numpy as np
import shapely
from shapely.geometry import Polygon, LineString
from geom import DATA, OUTLINE, CORES, PROG, interior
from png import Canvas

print('area', OUTLINE.area, 'bounds', OUTLINE.bounds)
mrr = OUTLINE.minimum_rotated_rectangle
print('mrr', list(mrr.exterior.coords))
coords = np.array(mrr.exterior.coords)
for i in range(4):
    d = coords[i + 1] - coords[i]
    print('edge', i, 'len', np.hypot(*d), 'angle', np.degrees(np.arctan2(d[1], d[0])))

for t, g in CORES:
    print(t, 'area', round(g.area, 2), 'centroid', [round(v, 2) for v in g.centroid.coords[0]], 'bounds', [round(v, 2) for v in g.bounds])

c = Canvas(-1, -1, 43, 40, ppm=26)
c.fill(OUTLINE, (235, 235, 235))
c.fill(interior(0.3), (250, 250, 245))
c.stroke(OUTLINE.boundary, (0, 0, 0), 2)
for t, g in CORES:
    col = (120, 120, 200) if t == 'staircase' else (200, 120, 120)
    c.fill(g, col)
    c.stroke(g.boundary, (0, 0, 0), 1)
# grid every 5 m world
for x in range(0, 45, 5):
    c.stroke(LineString([(x, -1), (x, 40)]), (210, 210, 210), 1)
    c.text(x + 0.1, -0.6, str(x), (150, 150, 150))
for y in range(0, 40, 5):
    c.stroke(LineString([(-1, y), (43, y)]), (210, 210, 210), 1)
    c.text(-0.9, y + 0.1, str(y), (150, 150, 150))
c.save('/home/agent/work/outline.png')
print('saved')
