import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import transform
import numpy as np

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])
print('area', outline.area, 'valid', outline.is_valid)

# dominant axis direction from long edges
coords = data['outline']
edges = []
n = len(coords)
for i in range(n):
    a = np.array(coords[i]); b = np.array(coords[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    if L > 2:
        ang = math.degrees(math.atan2(d[1], d[0])) % 180
        edges.append((L, ang, coords[i], coords[(i+1)%n]))
edges.sort(reverse=True)
for e in edges[:12]:
    print(round(e[0],2), round(e[1],2), e[2], e[3])
