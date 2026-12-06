import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/prompt.md')) if False else None
inp = {"floor_id": 2992, "units": 2, "outline": [[2.4, 9.56], [5.73, 11.38], [7.64, 12.42], [9.86, 13.64], [10.8, 14.15], [10.79, 14.18], [12.79, 15.11], [14.17, 15.75], [17.48, 17.3], [19.17, 18.09], [25.63, 21.1], [26.77, 21.63], [27.64, 22.04], [30.58, 23.41], [30.76, 23.01], [31.91, 23.55], [32.54, 23.84], [36.16, 16.09], [34.39, 15.26], [34.57, 14.88], [18.46, 7.36], [16.94, 6.65], [14.85, 5.68], [14.88, 5.63], [13.95, 5.12], [6.41, 1.0], [6.18, 1.43], [3.57, 0.0], [0.0, 7.64], [2.65, 9.09]], "plate_area": 337.97, "cores": [{"type": "shaft", "polygon": [[10.84, 13.67], [11.0, 13.76], [11.19, 13.35], [11.02, 13.27]]}, {"type": "shaft", "polygon": [[14.59, 6.04], [14.61, 6.01], [14.54, 5.98], [13.75, 7.68], [13.82, 7.71], [14.6, 6.05]]}, {"type": "shaft", "polygon": [[7.03, 11.59], [7.23, 11.17], [6.95, 11.03], [6.73, 11.43]]}, {"type": "staircase", "polygon": [[13.54, 14.97], [17.15, 7.24], [14.85, 6.16], [11.24, 13.9]]}, {"type": "shaft", "polygon": [[16.59, 9.25], [17.46, 7.38], [17.4, 7.35], [16.52, 9.22]]}, {"type": "shaft", "polygon": [[27.01, 21.26], [27.2, 20.84], [26.82, 20.66], [26.63, 21.08]]}, {"type": "shaft", "polygon": [[19.78, 15.86], [19.85, 15.71], [19.32, 15.47], [19.25, 15.61]]}, {"type": "shaft", "polygon": [[16.79, 14.36], [19.14, 15.46], [19.17, 15.39], [16.82, 14.3]]}, {"type": "shaft", "polygon": [[18.48, 17.28], [18.54, 17.31], [19.26, 15.76], [19.2, 15.73]]}], "programme": [{"unit_index": 0, "rooms": 2.5, "net_area": 73}, {"unit_index": 1, "rooms": 5.5, "net_area": 143}]}

out = Polygon(inp['outline'])
print('outline area', out.area, 'perimeter', out.length, 'valid', out.is_valid)

# edge directions
pts = inp['outline']
n = len(pts)
edges = []
for i in range(n):
    a = np.array(pts[i]); b = np.array(pts[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 180
    edges.append((L, ang, a, b))
for L, ang, a, b in sorted(edges, reverse=True):
    print(f'len {L:6.2f} ang {ang:7.2f}  {a} -> {b}')

theta = math.radians(25.03)
u = np.array([math.cos(theta), math.sin(theta)])
v = np.array([-math.sin(theta), math.cos(theta)])
def tf(p):
    p = np.array(p)
    return (float(p@u), float(p@v))

print('\noutline in rotated frame (u along 25.03deg, v perp):')
for p in pts:
    uu, vv = tf(p)
    print(f'  ({uu:7.3f}, {vv:7.3f})')

print('\ncores in rotated frame:')
for c in inp['cores']:
    poly = c['polygon']
    if isinstance(poly, dict): poly = poly['exterior']
    cp = [tf(p) for p in poly]
    us = [p[0] for p in cp]; vs = [p[1] for p in cp]
    print(c['type'], 'area', Polygon(poly).area, 'u', round(min(us),3), round(max(us),3), 'v', round(min(vs),3), round(max(vs),3))
    print('   ', [(round(a,3), round(b,3)) for a,b in cp])
