import json, math
from shapely.geometry import Polygon, Point
from shapely import affinity

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
core = Polygon(data['cores'][0]['polygon'])
print('plate area', outline.area, 'core area', core.area)

# main direction from long edge (13.89,0)->(21.38,5.73)... use edge (13.94,0.03)->(21.38,5.73)
import numpy as np
pts = data['outline']
# find longest edges
edges = []
n = len(pts)
for i in range(n):
    a = np.array(pts[i]); b = np.array(pts[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    edges.append((L, i, d/L))
edges.sort(reverse=True)
for L,i,d in edges[:8]:
    print(round(L,2), pts[i], pts[(i+1)%n], d, math.degrees(math.atan2(d[1],d[0])))
