import json, math
from shapely.geometry import Polygon
data = json.load(open('/home/agent/work/input.json'))
pts = data['outline']
n=len(pts)
print('n verts', n)
for i in range(n):
    a=pts[i]; b=pts[(i+1)%n]
    dx=b[0]-a[0]; dy=b[1]-a[1]
    L=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%180
    if L>0.4:
        print(f'{i:3d} {a} -> {b}  len={L:6.2f} ang={ang:7.2f}')
print('perimeter', Polygon(pts).length)
