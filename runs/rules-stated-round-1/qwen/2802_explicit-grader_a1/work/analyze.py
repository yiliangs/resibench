import json, re, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import transform

txt = open('/home/agent/work/prompt.md').read()
m = re.search(r'```json\n(.*?)\n```', txt, re.S)
data = json.loads(m.group(1))
json.dump(data, open('/home/agent/work/input.json','w'))

outline = Polygon(data['outline'])
print('area', outline.area, 'perimeter', outline.length)

# edge directions weighted by length, mod 90
from collections import defaultdict
coords = list(outline.exterior.coords)
buckets = defaultdict(float)
edges = []
for a,b in zip(coords[:-1], coords[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx,dy)
    ang = math.degrees(math.atan2(dy,dx)) % 90.0
    edges.append((a,b,L,ang))
    buckets[round(ang,1)] += L
tot = sum(buckets.values())
for ang,L in sorted(buckets.items(), key=lambda kv:-kv[1])[:12]:
    print(f'ang {ang:6.2f}  len {L:7.2f}  {100*L/tot:5.1f}%')

# main direction: weight around ~80.6 deg (long edges). compute weighted mean of angles near 80.6
num=den=0
for a,b,L,ang in edges:
    # long-axis edges have ang near 80.6 (mod 90)
    if 75 < ang < 86 and L > 1.0:
        num += ang*L; den += L
theta = num/den
print('main long-axis angle', theta, 'total len', den)
th = math.radians(theta)
# rotate so long axis -> y': x' = x*cos(th) ... rotation by (90-theta)? We want direction (cos th, sin th) -> (0,1)
# rotation by angle (90deg - th): R = [[cos r, -sin r],[sin r, cos r]] with r = 90-th
r = math.radians(90-theta)
c, s = math.cos(r), math.sin(r)
def rot(p):
    x,y = p
    return (c*x - s*y, s*x + c*y)
def rot_poly(poly):
    return transform(lambda x,y: (c*x - s*y, s*x + c*y), poly)

O = rot_poly(outline)
print('rotated bounds', O.bounds)
for i,core in enumerate(data['cores']):
    P = rot_poly(Polygon(core['polygon']))
    print(i, core['type'], 'bounds', tuple(round(v,3) for v in P.bounds), 'area', round(P.area,3))
    print('   verts', [(round(x,2),round(y,2)) for x,y in P.exterior.coords])

# width profile: at various y', intersection of outline with horizontal line
for yp in [0.5,2,4,6,8,10,11,12,13,14,16,18,20,22,23,24,26,28,30,31,32,33,34,35,36,38,40,42,44,45]:
    line = LineString([(-5,yp),(30,yp)])
    inter = O.intersection(line)
    if inter.is_empty: 
        print(yp, 'empty'); continue
    segs=[]
    if inter.geom_type=='LineString': segs=[inter]
    else: segs=list(inter.geoms)
    print(yp, [(round(g.bounds[0],2), round(g.bounds[2],2)) for g in segs])
