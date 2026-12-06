import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = data['outline']
cores = data['cores']

# principal direction: longest outline edges
edges=[]
n=len(outline)
for i in range(n):
    a=outline[i]; b=outline[(i+1)%n]
    L=math.hypot(b[0]-a[0],b[1]-a[1])
    ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%180
    edges.append((L,ang,a,b))
edges.sort(reverse=True)
tot=sum(e[0] for e in edges)
print("perimeter",tot)
for L,ang,a,b in edges[:12]:
    print(f"len {L:.2f} ang {ang:.2f} {a}->{b}")

# choose theta from dominant long edges
import collections
# weighted angle mod 90
th=-9.82
c=math.cos(math.radians(th)); s=math.sin(math.radians(th))
def uv(p): return (c*p[0]+s*p[1], -s*p[0]+c*p[1])
def xy(u,v): return (c*u - s*v, s*u + c*v)

ou=[uv(p) for p in outline]
print("outline u range", min(p[0] for p in ou), max(p[0] for p in ou))
print("outline v range", min(p[1] for p in ou), max(p[1] for p in ou))
print("plate area", Polygon(outline).area)
for i,core in enumerate(cores):
    poly=core['polygon']
    if isinstance(poly,dict): poly=poly['exterior']
    cu=[uv(p) for p in poly]
    us=[p[0] for p in cu]; vs=[p[1] for p in cu]
    print(i, core['type'], f"u[{min(us):.2f},{max(us):.2f}] v[{min(vs):.2f},{max(vs):.2f}] area {Polygon(poly).area:.2f}")
