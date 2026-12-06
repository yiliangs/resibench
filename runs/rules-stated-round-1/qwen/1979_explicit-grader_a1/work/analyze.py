import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'perimeter', outline.length)

# main directions: cluster edge angles mod 90
edges = list(zip(data['outline'], data['outline'][1:]+data['outline'][:1]))
from collections import defaultdict
angs = []
for a,b in edges:
    dx,dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx,dy)
    ang = math.degrees(math.atan2(dy,dx)) % 90
    angs.append((ang,L,a,b))
# cluster within 5 deg
angs.sort()
total = sum(L for _,L,_,_ in angs)
clusters=[]
cur=[angs[0]]
for item in angs[1:]:
    if item[0]-cur[-1][0] <= 5:
        cur.append(item)
    else:
        clusters.append(cur); cur=[item]
clusters.append(cur)
for c in clusters:
    L=sum(x[1] for x in c)
    if L/total >= 0.05:
        wavg = sum(x[0]*x[1] for x in c)/L
        print('cluster angle %.2f len %.1f (%.1f%%)'%(wavg,L,100*L/total))

# choose main angle
theta = math.radians(32.4)
u = (math.cos(theta), math.sin(theta))
v = (-math.sin(theta), math.cos(theta))
def rot(p):
    return (round(p[0]*u[0]+p[1]*u[1],2), round(-p[0]*u[1]+p[1]*u[0],2))
print('outline in rotated frame (s,t):')
print([rot(p) for p in data['outline']])
print('cores:')
for c in data['cores']:
    print(c['type'], [rot(p) for p in c['polygon']])
ro = Polygon([rot(p) for p in data['outline']])
print('rot bounds', ro.bounds)
