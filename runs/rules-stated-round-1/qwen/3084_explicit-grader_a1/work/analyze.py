import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/prompt.md')) if False else None
inp = {"floor_id": 3084, "units": 6, "outline": [[4.26, 1.25], [4.22, 1.23], [4.21, 1.26], [4.12, 1.22], [1.33, 7.91], [0.83, 9.11], [0.71, 9.4], [0.63, 9.58], [0.58, 9.71], [0.28, 10.43], [0.09, 10.88], [0.29, 10.96], [0.59, 11.08], [0.42, 11.47], [0.45, 11.49], [0.09, 12.32], [0.0, 12.52], [17.12, 19.78], [16.38, 21.53], [16.37, 21.53], [16.28, 21.74], [17.78, 22.37], [18.06, 22.49], [18.08, 22.44], [18.15, 22.28], [18.86, 20.62], [19.62, 20.94], [19.69, 20.78], [19.7, 20.78], [20.65, 18.53], [21.52, 16.46], [21.6, 16.28], [21.78, 15.84], [22.75, 16.25], [26.07, 17.66], [26.1, 17.68], [26.24, 17.73], [26.29, 17.75], [26.37, 17.53], [30.63, 6.45], [30.5, 6.4], [30.5, 6.39], [30.99, 5.06], [26.92, 3.34], [26.66, 3.96], [26.37, 4.64], [26.34, 4.63], [26.26, 4.6], [26.01, 5.18], [24.69, 8.34], [23.31, 7.76], [22.46, 7.4], [22.39, 7.37], [22.29, 7.33], [22.23, 7.31], [21.95, 7.19], [18.97, 5.93], [18.9, 5.9], [15.43, 4.44], [15.36, 4.41], [11.9, 2.96], [11.83, 2.93], [11.76, 2.9], [8.52, 1.55], [8.19, 1.41], [4.79, 0.0], [4.74, 0.12]], "plate_area": 362.35,
"cores": [{"type": "shaft", "polygon": [[13.11, 14.01], [15.08, 14.85], [15.14, 14.71], [13.17, 13.88]]}, {"type": "shaft", "polygon": [[5.76, 8.84], [5.5, 8.74], [5.39, 8.99], [5.65, 9.1]]}, {"type": "staircase", "polygon": [[0.45, 11.49], [0.0, 12.52], [17.12, 19.78], [17.16, 19.68], [17.34, 19.76], [17.35, 19.74], [18.78, 20.35], [19.51, 20.66], [21.64, 15.59], [21.63, 15.59], [22.08, 14.51], [19.9, 13.59], [17.79, 18.62], [17.78, 18.62], [17.73, 18.75], [7.13, 14.32], [0.6, 11.55]]}, {"type": "shaft", "polygon": [[3.09, 9.8], [3.15, 9.66], [1.19, 8.83], [1.13, 8.96]]}, {"type": "shaft", "polygon": [[8.07, 11.74], [6.1, 10.9], [6.04, 11.04], [8.01, 11.88]]}, {"type": "elevator", "polygon": [[17.91, 22.18], [18.51, 20.77], [17.22, 20.22], [16.62, 21.63]]}, {"type": "shaft", "polygon": [[17.27, 15.6], [15.31, 14.77], [15.26, 14.91], [17.21, 15.74]]}, {"type": "shaft", "polygon": [[10.22, 12.63], [8.25, 11.79], [8.19, 11.93], [10.16, 12.77]]}, {"type": "shaft", "polygon": [[20.71, 11.68], [20.65, 11.8], [22.83, 12.73], [22.88, 12.6]]}]}

out = Polygon(inp['outline'])
print('plate area', out.area)

# dominant direction mod 90, weighted by edge length
from collections import defaultdict
edges = []
pts = inp['outline']
n = len(pts)
tot = 0
for i in range(n):
    x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
    L = math.hypot(x2-x1,y2-y1)
    a = math.degrees(math.atan2(y2-y1,x2-x1)) % 90
    edges.append((a,L))
    tot += L
# cluster within 5 deg
best = None
for a0,_ in edges:
    cluster = [(a,L) for a,L in edges if min(abs(a-a0),90-abs(a-a0))<=5]
    w = sum(L for _,L in cluster)
    if w >= 0.10*tot:
        # circular mean mod 90
        s = sum(L*math.sin(4*math.radians(a)) for a,L in cluster)
        c = sum(L*math.cos(4*math.radians(a)) for a,L in cluster)
        m = math.degrees(math.atan2(s,c))/4 % 90
        if best is None or w > best[0]:
            best = (w,m)
print('perimeter',tot,'dominant dir weight',best[0]/tot,'angle',best[1])
th = math.radians(best[1])
def uv(p):
    x,y=p
    return (x*math.cos(th)+y*math.sin(th), -x*math.sin(th)+y*math.cos(th))
def world(u,v):
    return (u*math.cos(th)-v*math.sin(th), u*math.sin(th)+v*math.cos(th))

for c in inp['cores']:
    poly = Polygon(c['polygon'])
    uvs = [uv(p) for p in c['polygon']]
    us=[p[0] for p in uvs]; vs=[p[1] for p in uvs]
    print(c['type'], 'area %.2f'%poly.area, 'u %.2f-%.2f v %.2f-%.2f'%(min(us),max(us),min(vs),max(vs)))

print('outline uv bounds:')
uvs=[uv(p) for p in pts]
print('u %.2f-%.2f v %.2f-%.2f'%(min(p[0] for p in uvs),max(p[0] for p in uvs),min(p[1] for p in uvs),max(p[1] for p in uvs)))
# staircase inner edge v values
for p in [[0.6,11.55],[7.13,14.32],[17.73,18.75],[17.78,18.62],[19.9,13.59],[22.08,14.51],[21.63,15.59],[19.51,20.66]]:
    print(p, '-> uv %.3f %.3f'%uv(p))
json.dump({'theta_deg':best[1]}, open('/home/agent/work/theta.json','w'))
