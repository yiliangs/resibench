import json, re, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

txt = open('/home/agent/work/prompt.md').read()
m = re.search(r'```json\n(.*?)\n```', txt, re.S)
data = json.loads(m.group(1))
outline = Polygon(data['outline'])
print('area', outline.area, 'bounds', outline.bounds)

cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    cores.append((c['type'], poly))
    print(c['type'], round(poly.area,2), poly.centroid.coords[0], poly.bounds)

# axis from staircase centroids
stairs = [p.centroid.coords[0] for t,p in cores if t=='staircase']
stairs.sort(key=lambda c: c[0])
print('stair centroids', stairs)
import numpy as np
p0 = np.array(stairs[0]); p2 = np.array(stairs[2])
u = (p2-p0); u = u/np.linalg.norm(u)   # along bar, pointing NW
v = np.array([u[1], -u[0]])            # perpendicular
# choose v pointing NE (positive x)
if v[0] < 0: v = -v
print('u', u, 'v', v)
origin = np.array(outline.bounds[:2])
def tf(pts):
    pts = np.array(pts) - origin
    return np.stack([pts@u, pts@v], axis=1)

ot = tf(data['outline'])
print('outline in s,t bounds', ot.min(axis=0), ot.max(axis=0))
np.set_printoptions(precision=2, suppress=True)
print('outline transformed:')
for pt in ot: print(list(pt))
for t,p in cores:
    ct = tf(list(p.exterior.coords))
    print(t, 'transformed:', [list(q) for q in ct])
