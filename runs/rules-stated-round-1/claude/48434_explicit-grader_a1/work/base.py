import json,math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
d=json.load(open('input.json'))
o=d['outline']
s=0;w=0
for i in range(len(o)):
    a=o[i];b=o[(i+1)%len(o)]
    L=math.dist(a,b); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    if 44<ang<50: s+=ang*L;w+=L
T=math.radians(s/w)
C,S=math.cos(T),math.sin(T)
def fw(p): x,y=p; return (x*C+y*S, -x*S+y*C)
def bw(p): u,v=p; return (u*C-v*S, u*S+v*C)
OUT=Polygon([fw(p) for p in o])
CORES=[(c['type'],Polygon([fw(p) for p in c['polygon']])) for c in d['cores']]
