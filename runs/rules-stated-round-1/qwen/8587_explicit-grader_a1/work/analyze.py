import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/prompt.md')) if False else None
inp = {"floor_id": 8587, "units": 6, "outline": [[15.04, 9.57], [14.19, 9.83], [4.97, 12.68], [4.82, 12.72], [0.0, 14.21], [0.58, 16.07], [0.39, 16.12], [0.3, 16.15], [0.21, 16.18], [0.0, 16.24], [1.48, 21.04], [2.58, 24.6], [2.65, 24.58], [2.97, 24.48], [2.96, 24.45], [8.24, 22.82], [8.8, 22.65], [8.95, 23.12], [9.02, 23.37], [9.36, 24.45], [9.47, 24.82], [9.48, 24.84], [9.49, 24.87], [9.81, 24.77], [9.81, 24.74], [12.41, 23.93], [12.42, 23.96], [12.59, 23.91], [12.81, 23.84], [12.76, 23.66], [15.51, 22.81], [18.81, 21.8], [18.99, 21.74], [24.83, 19.94], [24.89, 20.12], [24.92, 20.11], [25.08, 20.06], [25.28, 20.0], [26.18, 19.72], [27.91, 19.19], [28.17, 19.11], [28.24, 19.08], [28.19, 18.9], [34.39, 16.99], [34.54, 16.94], [40.41, 15.13], [40.47, 15.31], [40.86, 15.19], [40.85, 15.16], [42.28, 14.72], [43.4, 14.38], [43.4, 14.41], [43.69, 14.32], [43.79, 14.29], [43.72, 14.05], [47.53, 12.87], [49.95, 12.13], [49.4, 10.33], [49.55, 10.28], [49.52, 10.19], [49.58, 10.17], [47.99, 5.32], [46.42, 0.52], [46.38, 0.53], [46.33, 0.38], [46.21, 0.42], [46.08, 0.0], [36.1, 3.08], [35.78, 3.18], [32.2, 4.28], [30.8, 4.71], [30.65, 4.76], [30.63, 4.76], [30.56, 4.79], [30.04, 4.95], [20.52, 7.88], [20.37, 7.93], [15.28, 9.5]], "plate_area": 613.66,
 "cores": [{"type": "staircase", "polygon": [[23.66, 14.76], [25.16, 19.61], [27.79, 18.8], [26.3, 13.94]]}, {"type": "elevator", "polygon": [[23.98, 13.12], [24.35, 14.34], [25.52, 13.98], [25.14, 12.76]]}, {"type": "elevator", "polygon": [[39.84, 9.54], [41.06, 9.16], [40.68, 7.9], [39.45, 8.28]]}, {"type": "elevator", "polygon": [[8.86, 19.12], [10.06, 18.75], [9.67, 17.49], [8.86, 17.74], [8.47, 17.86]]}, {"type": "staircase", "polygon": [[8.98, 22.17], [9.01, 22.16], [9.69, 24.35], [12.29, 23.54], [11.7, 21.63], [11.73, 21.61], [10.85, 18.74], [8.18, 19.56]]}, {"type": "staircase", "polygon": [[40.15, 12.89], [40.73, 14.77], [43.27, 13.99], [42.69, 12.1], [42.72, 12.09], [41.82, 9.16], [39.12, 9.99], [40.03, 12.92]]}],
 "programme": [{"unit_index": 0, "rooms": 2.5, "net_area": 61}, {"unit_index": 1, "rooms": 2.5, "net_area": 51}, {"unit_index": 2, "rooms": 2.5, "net_area": 62}, {"unit_index": 3, "rooms": 2.5, "net_area": 53}, {"unit_index": 4, "rooms": 2.5, "net_area": 53}, {"unit_index": 5, "rooms": 2.5, "net_area": 61}]}
json.dump(inp, open('/home/agent/work/input.json','w'))

poly = Polygon(inp['outline'])
print('area', poly.area)
# edge directions weighted
edges = []
pts = inp['outline']
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1)%len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    edges.append((L, ang, a, b))
edges.sort(reverse=True)
for L, ang, a, b in edges[:12]:
    print(round(L,2), round(ang,2), a, b)
theta = math.radians(edges[0][1]-180)
u = (math.cos(theta), math.sin(theta)); n = (-math.sin(theta), math.cos(theta))
print('theta deg', math.degrees(theta))
def sn(p): return (p[0]*u[0]+p[1]*u[1], p[0]*n[0]+p[1]*n[1])
ss = [sn(p) for p in pts]
print('s range', min(x[0] for x in ss), max(x[0] for x in ss))
print('n range', min(x[1] for x in ss), max(x[1] for x in ss))
for c in inp['cores']:
    cp = c['polygon'] if isinstance(c['polygon'], list) else c['polygon']['exterior']
    cs = [sn(p) for p in cp]
    print(c['type'], 's', round(min(x[0] for x in cs),3), round(max(x[0] for x in cs),3), 'n', round(min(x[1] for x in cs),3), round(max(x[1] for x in cs),3), 'area', round(Polygon(cp).area,2))
