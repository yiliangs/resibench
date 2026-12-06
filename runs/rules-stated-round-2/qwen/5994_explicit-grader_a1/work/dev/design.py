import sys, math, json
sys.path.insert(0, '/home/agent/work/dev')
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union, transform as sh_transform
from geom import outline, cores, DATA

def rot(deg):
    a=math.radians(deg)
    def f(x,y,z=None): return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
    return f
# local->world: lower +26.4, upper +21.3
L2W=rot(26.4); U2W=rot(21.3)
def lw(pts): return sh_transform(L2W, Polygon(pts))
def uw(pts): return sh_transform(U2W, Polygon(pts))

FAC=0.3
spaces=[]  # (worldpoly, label dict, is_open_boundary_list)
def add(poly, typ, unit=None):
    lb={'type':typ}
    if unit is not None: lb['unit']=unit
    spaces.append((poly,lb))
    return poly

# ---------------- LOWER WING (frame L) ----------------
# local x left~15.77 right~36.3 ; y bottom~-7.83 top~12.88
# stair x[30.13,37.08] y[1.71,6.11]; elevator x[28.17,29.88] y[3.89,5.47]
Lx0=15.77; LxR=36.30
cx0,cx1=26.90,28.15   # corridor x
# U1 bottom-left big (unit1 134)
U1=lw([(Lx0,-7.83),(cx0,-7.83),(cx0,6.8),(Lx0,6.8)])
# U2 bottom-right small (unit2 71)
U2=lw([(cx1,-7.83),(LxR,-7.83),(LxR,1.0),(cx1,1.0)])
# U0 top strip + left extension (unit0 98)
U0=lw([(Lx0,6.8),(cx0,6.8),(cx0,7.5),(LxR,7.5),(LxR,12.88),(Lx0,12.88)])
# corridor lower: vertical + arm above stair
CL=lw([(cx0,-1.0),(cx1,-1.0),(cx1,6.2),(LxR,6.2),(LxR,7.5),(cx0,7.5)])
# note U2 right of corridor below y1.0 ; corridor vertical right edge cx1 touches U2 for y[-1,1]
add(U1,'living',1)  # placeholder labels; will subdivide later
add(U2,'living',2)
add(U0,'living',0)
add(CL,'corridor')

# ---------------- UPPER WING (frame U) ----------------
# local x left~13.8 right~35.5 ; y bottom~14.2 top~35.39
# stair x[27.35,34.34] y[21.55,25.96]; elevator x[25.35,27.08] y[22.16,23.75]
Ux0=13.80; UxR=35.50
dx0,dx1=24.10,25.35
# U5 top-left big (unit5 126)
U5=uw([(Ux0,21.0),(dx0,21.0),(dx0,35.39),(Ux0,35.39)])
# U3 top-right small (unit3 72)
U3=uw([(dx1,26.8),(UxR,26.8),(UxR,35.39),(dx1,35.39)])
# U4 bottom strip + left extension (unit4 96)
U4=uw([(Ux0,14.2),(UxR,14.2),(UxR,18.3),(dx0,18.3),(dx0,21.0),(Ux0,21.0)])
# corridor upper: vertical + arm below stair
CU=uw([(dx0,18.3),(dx1,18.3),(dx1,20.0),(UxR,20.0),(UxR,21.55),(dx0,21.55)])
add(U5,'living',5)
add(U3,'living',3)
add(U4,'living',4)
add(CU,'corridor')

# ---------------- emit walls ----------------
def edges_of(poly):
    cs=list(poly.exterior.coords)
    return [(tuple(round(v,2) for v in a),tuple(round(v,2) for v in b)) for a,b in zip(cs,cs[1:])]
outline_edges=set()
oc=list(outline.exterior.coords)
for a,b in zip(oc,oc[1:]):
    outline_edges.add((tuple(round(v,2) for v in a),tuple(round(v,2) for v in b)))
def on_outline(a,b):
    # check midpoint near outline boundary
    m=((a[0]+b[0])/2,(a[1]+b[1])/2)
    return outline.boundary.distance(Point(m))<0.05
from collections import defaultdict
cnt=defaultdict(int)
for poly,lb in spaces:
    for e in edges_of(poly):
        key=tuple(sorted(e))
        cnt[key]+=1
walls=[]
seen=set()
for poly,lb in spaces:
    for a,b in edges_of(poly):
        key=tuple(sorted((a,b)))
        if key in seen: continue
        seen.add(key)
        if on_outline(a,b): continue
        walls.append({'path':[list(a),list(b)],'thickness':0.2})
labels=[]
for poly,lb in spaces:
    p=poly.representative_point()
    labels.append({'at':[round(p.x,2),round(p.y,2)],**lb})
out={'facade':FAC,'walls':walls,'labels':labels,'doors':[]}
json.dump(out,open('/home/agent/work/dev/v1.json','w'))
# report areas (gross local)
for poly,lb in spaces:
    print(lb, 'gross', round(poly.area,1))
print('n walls',len(walls))
