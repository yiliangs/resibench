import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely import affinity

data = json.load(open('/home/agent/work/prompt.md')) if False else None
inp = {"floor_id": 49307, "units": 4, "outline": [[11.84, 18.25], [11.34, 18.71], [10.81, 19.2], [9.74, 20.18], [8.9, 20.95], [7.95, 21.82], [6.02, 23.59], [5.06, 24.47], [4.85, 24.46], [4.23, 24.4], [0.0, 28.27], [1.23, 29.62], [1.71, 30.14], [1.71, 30.09], [2.51, 30.15], [7.13, 35.18], [8.77, 36.98], [8.92, 36.85], [9.02, 36.75], [9.02, 36.74], [10.26, 35.6], [11.82, 34.18], [12.09, 34.48], [12.28, 34.69], [12.5, 34.92], [17.2, 30.62], [18.61, 30.35], [18.73, 30.33], [18.98, 29.4], [19.13, 28.85], [19.52, 28.49], [21.33, 26.83], [21.57, 26.61], [20.88, 25.86], [21.49, 25.3], [24.34, 22.7], [25.37, 21.75], [26.7, 20.54], [27.16, 21.06], [27.36, 21.28], [27.6, 21.07], [28.81, 19.96], [29.15, 19.65], [29.49, 19.33], [29.8, 19.05], [31.32, 18.78], [31.32, 18.77], [31.7, 17.37], [31.72, 17.29], [32.38, 16.69], [36.44, 12.97], [36.02, 12.51], [35.77, 12.24], [37.9, 10.28], [38.81, 9.45], [38.77, 9.41], [38.58, 9.2], [36.96, 7.43], [32.55, 2.62], [32.53, 2.03], [32.53, 1.82], [31.71, 0.93], [30.86, 0.0], [26.7, 3.81], [26.71, 4.07], [26.74, 4.72], [26.62, 4.71], [25.86, 5.41], [25.74, 5.52], [24.53, 6.62], [23.82, 7.28], [23.77, 7.32], [22.85, 8.17], [21.7, 9.22], [20.91, 9.95], [19.96, 10.83], [19.49, 10.82], [19.06, 10.82], [19.07, 10.83], [15.91, 13.72], [15.89, 13.7], [15.44, 14.11], [15.33, 14.21], [15.0, 14.52], [14.25, 15.21], [11.85, 17.41]], "plate_area": 520.48, "cores": [{"type": "staircase", "polygon": {"exterior": [[31.2, 18.65], [31.6, 17.18], [31.51, 17.08], [31.51, 17.07], [27.97, 13.2], [26.06, 14.95], [29.71, 18.93]], "holes": [[[27.97, 15.27], [28.11, 15.14], [28.15, 15.18], [28.19, 15.14], [29.41, 16.48], [29.37, 16.51], [29.27, 16.61], [29.23, 16.65], [28.0, 15.31]]]}}, {"type": "staircase", "polygon": {"exterior": [[17.11, 30.49], [18.61, 30.21], [19.01, 28.74], [18.92, 28.63], [15.38, 24.76], [13.46, 26.51], [17.0, 30.37]], "holes": [[[15.38, 26.83], [15.53, 26.7], [15.56, 26.73], [15.6, 26.7], [16.82, 28.04], [16.78, 28.07], [16.68, 28.17], [16.64, 28.2], [15.41, 26.87]]]}}], "programme": [{"unit_index": 0, "rooms": 4.5, "net_area": 104}, {"unit_index": 1, "rooms": 4.5, "net_area": 105}, {"unit_index": 2, "rooms": 3.5, "net_area": 87}, {"unit_index": 3, "rooms": 3.5, "net_area": 87}]}
json.dump(inp, open('/home/agent/work/input.json','w'))

out = Polygon(inp['outline'])
print('area', out.area, 'perimeter', out.length)

# dominant direction: length-weighted angles mod 90
import collections
buckets = collections.defaultdict(float)
pts = inp['outline']
for i in range(len(pts)):
    x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
    L = math.hypot(x2-x1,y2-y1)
    a = math.degrees(math.atan2(y2-y1,x2-x1)) % 90
    buckets[round(a,1)] += L
top = sorted(buckets.items(), key=lambda kv:-kv[1])[:8]
print('angle buckets mod90:', top)
# cluster around best
best = top[0][0]
tot=0; sx=0
for a,L in buckets.items():
    d = (a-best+45)%90-45
    if abs(d)<5:
        tot+=L; sx+=L*d
ang = best + sx/tot
print('main angle mod 90:', ang, 'weight', tot)
theta = math.radians(ang)
# local frame: u along direction (cos,sin) of angle ang (pointing up-right?) choose x' along band
def to_local(p):
    x,y=p
    return (x*math.cos(theta)+y*math.sin(theta), -x*math.sin(theta)+y*math.cos(theta))
def to_world(p):
    x,y=p
    return (x*math.cos(theta)-y*math.sin(theta), x*math.sin(theta)+y*math.cos(theta))

loc = [to_local(p) for p in pts]
xs=[p[0] for p in loc]; ys=[p[1] for p in loc]
print('local bbox', min(xs),max(xs),min(ys),max(ys))
lp = Polygon(loc)
print('local area', lp.area)
for i,c in enumerate(inp['cores']):
    e=[to_local(p) for p in c['polygon']['exterior']]
    cp=Polygon(e)
    print('core',i,'bbox',[round(v,2) for v in cp.bounds],'area',round(cp.area,2))
    print('  ext local', [[round(a,2),round(b,2)] for a,b in e])
# print outline local vertices
print('outline local:')
print([[round(a,2),round(b,2)] for a,b in loc])
