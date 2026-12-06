import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely import affinity

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area, 'given', data['plate_area'])
mrr = outline.minimum_rotated_rectangle
xs, ys = mrr.exterior.coords.xy
pts = list(zip(xs, ys))
print('mrr', pts)
# edge vectors
import numpy as np
P = np.array(pts[:4])
edges = np.roll(P, -1, axis=0) - P
lens = np.linalg.norm(edges, axis=1)
print('edge lens', lens)
long_i = int(np.argmax(lens))
v = edges[long_i] / lens[long_i]
ang = math.atan2(v[1], v[0])
print('long axis angle deg', math.degrees(ang))
# rotate so long axis -> x
rot = -ang
def R(poly):
    return affinity.rotate(poly, math.degrees(rot), origin=(0,0))
ro = R(outline)
print('rotated bounds', ro.bounds)
for c in data['cores']:
    cp = Polygon(c['polygon'])
    rc = R(cp)
    print(c['type'], 'area', round(cp.area,2), 'rot bounds', tuple(round(x,2) for x in rc.bounds), 'center', tuple(round(x,2) for x in rc.centroid.coords[0]))
print('rotated outline coords:')
print([[round(x,2),round(y,2)] for x,y in ro.exterior.coords])
