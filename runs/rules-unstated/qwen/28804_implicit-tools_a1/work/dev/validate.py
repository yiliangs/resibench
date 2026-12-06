import numpy as np, math
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
exec(open('/home/agent/work/dev/build2.py').read().split('# check')[0])
# work in LOCAL
OUTL=Polygon([loc(p) for p in outline]) if False else None
# rebuild local outline/core
import json
outlineL=[[0.17,5.82]]  # placeholder
# transform outline & core to local
def L(p):
    q=R@np.array(p); return (q[0],q[1])
outline=[[0.17,5.82],[0.0,5.88],[3.11,14.27],[3.94,16.52],[4.04,16.48],[4.05,16.51],[11.03,13.92],[12.54,13.36],[12.66,13.7],[12.73,13.88],[13.02,14.65],[13.17,15.08],[13.18,15.08],[13.26,15.3],[22.28,11.96],[22.61,11.84],[18.76,1.46],[18.75,1.46],[18.66,1.21],[18.65,1.19],[16.83,1.86],[16.34,2.04],[15.58,0.0],[14.63,0.35],[13.13,0.91],[13.42,1.71],[9.3,3.24],[8.69,1.6],[8.58,1.28],[7.26,1.77],[4.42,2.82],[4.15,2.92],[3.86,2.13],[1.4,3.04],[1.92,4.44],[2.16,5.08]]
core=[[9.49,11.79],[11.79,10.93],[10.22,6.68],[7.91,7.54]]
OUTL=Polygon([L(p) for p in outline]); COREL=Polygon([L(p) for p in core])
USABLEL=OUTL.buffer(-FAC).difference(COREL)
wp=[]
for pts,t in walls:
    if t>0: wp.append(LineString(pts).buffer(t/2.0,cap_style=2))
wallsu=unary_union(wp)
# core clearance: walls must not intrude into core
intr=wallsu.intersection(COREL).area
print("wall intrusion into core:",round(intr,4))
# door cut
def cut_door(wu,x,y,w):
    # find wall direction: sample which axis has wall
    # try horizontal and vertical opening
    best=None
    for orient in ['h','v']:
        if orient=='h': bx=box(x-w/2,y-0.3,x+w/2,y+0.3)
        else: bx=box(x-0.3,y-w/2,x+0.3,y+w/2)
        # door must be on a wall: check point in wallsu
        best=bx
    return wu
# verify each door point on a wall
for x,y,w,k in doors:
    on=wallsu.contains(Point(x,y)) or wallsu.boundary.distance(Point(x,y))<0.02
    print("door",(x,y),k,"onwall",on)
# cut doors properly: determine orientation by nearest wall segment
def door_box(x,y,w):
    # find segment whose buffer contains point
    cand=[]
    for pts,t in walls:
        if t<=0: continue
        ls=LineString(pts)
        if ls.distance(Point(x,y))<t/2+0.01:
            # direction
            cs=list(pts)
            dx=cs[-1][0]-cs[0][0]; dy=cs[-1][1]-cs[0][1]
            if abs(dx)>=abs(dy):
                cand.append(box(x-w/2,y-(t/2+0.05),x+w/2,y+(t/2+0.05)))
            else:
                cand.append(box(x-(t/2+0.05),y-w/2,x+(t/2+0.05),y+w/2))
    return unary_union(cand) if cand else box(x-0.01,y-0.01,x+0.01,y+0.01)
cuts=unary_union([door_box(x,y,w) for x,y,w,k in doors])
free_open=USABLEL.difference(wallsu.difference(cuts))
comps=list(free_open.geoms) if isinstance(free_open,MultiPolygon) else [free_open]
# which component contains public corridor label
def comp_of(pt):
    for c in comps:
        if c.contains(Point(pt)): return c
    return None
pub=comp_of(labpts['C'])
print("public corridor comp area",round(pub.area,2) if pub else None)
# every room label must be in same component as public (reachable) OR check via entrance
# Actually rooms connect to pub through entrance doors -> all should be one component if all doors cut
allc=comp_of(labpts['C'])
missing=[]
for i in S:
    c=comp_of(labpts[i])
    if c is None or not c.equals(allc):
        # check if intersects
        if c is None or c.intersection(allc).area<0.01:
            missing.append(i)
print("rooms NOT connected to public corridor:",missing)
print("num components",len(comps))
for c in sorted(comps,key=lambda c:-c.area)[:6]:
    ls=[i for i in S if c.contains(Point(labpts[i]))]
    print(round(c.area,2),ls)
