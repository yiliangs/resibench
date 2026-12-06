import math
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from shapely import get_parts
import finalize as F, check
from check import P, INNER, CORES_U, wall_poly, to_global

wu=unary_union([wall_poly(w) for w in F.walls if w['thickness']>0])
free=INNER.difference(CORES_U).difference(wu)
comps=[c for c in get_parts(free) if c.area>1e-6]
rooms=[]
for c in comps:
    for l in F.labels:
        if c.contains(Point(l['at'])): rooms.append((c,l)); break

# main direction mod90 from GLOBAL outline
import json
GLOB=json.load(open('/home/agent/work/input.json'))['outline']
sx=sy=0
n=len(GLOB)
for i in range(n):
    x1,y1=GLOB[i]; x2,y2=GLOB[(i+1)%n]
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
    a=math.degrees(math.atan2(dy,dx))%90
    if 65<a<77:
        sx+=L*math.cos(math.radians(4*a)); sy+=L*math.sin(math.radians(4*a))
main=(math.degrees(math.atan2(sy,sx))/4)%90
print('main dir mod90', round(main,2))
def angdist(a,b):
    d=abs(a-b)%90
    return min(d,90-d)
tot=0; ok=0; off=[]
for c,l in rooms:
    if l.get('unit') is None: continue
    coords=list(c.exterior.coords)
    for a,b in zip(coords,coords[1:]):
        # to global
        ga=to_global(a); gb=to_global(b)
        L=math.dist(ga,gb)
        if L<=0.5: continue
        ang=math.degrees(math.atan2(gb[1]-ga[1],gb[0]-ga[0]))%90
        tot+=L
        if angdist(ang,main)<=2.0: ok+=L
        else: off.append((round(L,2),round(ang,1),l['type'],l.get('unit')))
print('angle regularity %', round(100*ok/tot,2), 'need>=73.2')
print('off-axis edges>0.5:', sorted(off,reverse=True)[:12])

# corridor width: erode public corridor by 0.6
cor=[c for c,l in rooms if l['type']=='corridor' and l.get('unit') is None]
corU=unary_union(cor)
er=corU.buffer(-0.6)
print('corridor eroded parts', len(get_parts(er)) if er.geom_type=='MultiPolygon' else (0 if er.is_empty else 1), 'area', round(er.area,2))
# staircase adjacency: corridor touches staircase top edge Y13.44 X8.65-12.85
stair=[Polygon(c) for t,c in __import__('frame').CORES if t=='staircase'][0]
print('corridor touches staircase', corU.distance(stair)<0.25)
