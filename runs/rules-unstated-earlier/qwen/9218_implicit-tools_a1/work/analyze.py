import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'perimeter', outline.length)

# dominant angle from long edges
coords = data['outline']
edges = []
for i in range(len(coords)):
    a = coords[i]; b = coords[(i+1) % len(coords)]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    if L > 3:
        ang = math.degrees(math.atan2(dy, dx)) % 90
        edges.append((L, ang))
for L, ang in sorted(edges, reverse=True):
    print(f'len {L:.2f} ang {ang:.3f}')
