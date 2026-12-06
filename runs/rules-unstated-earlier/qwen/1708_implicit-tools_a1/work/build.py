import json
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, nearest_points
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
k=0.1225; m=0.1187; det=1+m*k
def fwd(p):
    x,y=p; return (x+k*y-3.31, y-m*x+0.393)
def inv(p):
    X,Y=p; y=(Y+m*X+3.31*m-0.393)/det; x=X+3.31-k*y; return (x,y)
def R(p): return (round(p[0],2), round(p[1],2))
def dpath(pts): return [R(inv(p)) for p in pts]

outline=Polygon(inp['outline'])
FAC=0.3
usable=outline.buffer(-FAC, join_style=2)
cores=[]
for c in inp['cores']:
    poly=c['polygon']
    if isinstance(poly,dict): rp=Polygon(poly['exterior'],poly.get('holes',[]))
    else: rp=Polygon(poly)
    cores.append((c['type'],rp))

# ---- parameters ----
y0=9.0; y2=19.5; ycn=22.0
CW=5.5; CE=7.33   # corridor west/east

walls=[]   # (design_pts, thickness)
def W(pts,t): walls.append((pts,t))

# demising / corridor
W([(-0.8,y0),(7.4,y0)],0.2)
W([(CE,y0),(CE,10.0)],0.2)
W([(CW,y0-0.1),(CW,ycn+0.1)],0.2)
W([(CE,15.5),(CE,ycn+0.1)],0.2)
W([(CW-0.1,ycn),(CE+0.1,ycn)],0.2)
W([(7.3,15.75),(12.9,15.75)],0.18)   # pocket south (bedA)
W([(-0.8,y2),(CW+0.1,y2)],0.2)       # unit2 north
W([(-0.8,ycn),(12.9,ycn)],0.2)       # north cap south / corridor north

# unit0 internal
W([(-0.8,4.3),(7.7,4.3)],0.18)
W([(7.7,4.3),(12.9,4.3)],0.0)        # living/kitchen open
W([(3.0,-0.2),(3.0,4.3)],0.18)
W([(5.8,-0.2),(5.8,4.3)],0.18)
W([(-0.8,5.6),(6.0,5.6)],0.18)
W([(3.0,5.6),(3.0,y0+0.1)],0.18)
W([(5.0,5.6),(5.0,y0+0.1)],0.18)
W([(6.0,5.6),(6.0,y0+0.1)],0.18)
W([(7.7,4.3),(7.7,9.8)],0.18)

# unit2 internal
W([(-0.8,13.0),(CW,13.0)],0.18)
W([(-0.8,16.0),(CW,16.0)],0.18)
W([(3.5,13.0),(3.5,16.0)],0.18)
W([(-0.8,14.5),(3.5,14.5)],0.18)

# unit1 internal
W([(9.5,15.75),(9.5,ycn)],0.18)
W([(9.5,20.0),(12.9,20.0)],0.18)
W([(6.0,ycn),(6.0,27.5)],0.18)
W([(-0.8,24.0),(6.0,24.0)],0.18)
W([(2.5,y2),(2.5,ycn)],0.18)

# core ring walls
core_rings=[]
for typ,rp in cores:
    t=0.15 if typ=='staircase' else 0.1
    ring=rp.buffer(t/2, join_style=2)
    core_rings.append((typ,rp,ring,t))

# build real wall polys
wall_polys=[]
real_walls=[]
for pts,t in walls:
    rp=dpath(pts)
    real_walls.append({"path":rp,"thickness":t})
    eff=t if t>0 else 0.02
    wall_polys.append(LineString(rp).buffer(eff/2, join_style=2, cap_style=2))
for typ,rp,ring,t in core_rings:
    path=[R(p) for p in ring.exterior.coords]
    real_walls.append({"path":path,"thickness":t})
    wall_polys.append(ring)
    wall_polys.append(rp)
walls_union=unary_union(wall_polys)
free=usable.difference(walls_union)
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]

labels=[
 # unit0
 ((1.2,2.0),'bedroom',0),((4.2,2.0),'bedroom',0),((9.5,2.5),'living',0),
 ((1.2,7.3),'bedroom',0),((4.0,7.3),'bathroom',0),((5.5,7.3),'storeroom',0),
 ((10.0,7.5),'kitchen',0),((6.8,7.0),'corridor',0),
 # unit2
 ((2.0,11.0),'living',2),((1.0,13.7),'kitchen',2),((1.0,15.2),'bathroom',2),
 ((4.5,14.5),'corridor',2),((2.0,17.8),'bedroom',2),
 # unit1
 ((10.5,14.0),'bedroom',1),((8.4,18.5),'corridor',1),((11.0,17.5),'bedroom',1),
 ((11.0,20.7),'bathroom',1),((9.5,24.5),'living',1),((2.5,23.0),'bedroom',1),
 ((2.5,25.8),'kitchen',1),((1.0,20.7),'storeroom',1),((4.0,20.7),'bathroom',1),
 # public corridor
 ((6.4,12.0),'corridor',None),
]
real_labels=[]
unit_area={0:0.0,1:0.0,2:0.0}
report=[]
for pt,typ,u in labels:
    rp=Point(inv(pt))
    hit=[c for c in comps if c.contains(rp)]
    if not hit:
        report.append((typ,u,'NO HIT',pt)); continue
    a=hit[0].area
    real_labels.append({"at":R(inv(pt)),"type":typ,**({"unit":u} if u is not None else {})})
    if u is not None: unit_area[u]+=a
    report.append((typ,u,round(a,2),pt))

# doors (design points on walls)
doors_design=[
 ((6.8,y0),1.0,'entrance'),      # unit0 hall -> corridor
 ((1.0,4.3),0.8,'room'),((4.2,4.3),0.8,'room'),((6.5,4.3),0.8,'room'),
 ((1.0,5.6),0.8,'room'),((4.0,5.6),0.8,'room'),((5.5,5.6),0.8,'room'),
 ((7.7,7.5),0.8,'room'),
 ((CW,14.5),1.0,'entrance'),     # unit2 hall -> corridor
 ((4.5,13.0),0.8,'room'),((4.5,16.0),0.8,'room'),((3.5,13.7),0.8,'room'),((3.5,15.2),0.8,'room'),
 ((CE,18.0),1.0,'entrance'),     # unit1 hall -> corridor
 ((9.0,15.75),0.8,'room'),       # bedA -> hall
 ((9.5,17.5),0.8,'room'),((9.5,20.7),0.8,'room'),((8.5,ycn),0.8,'room'),
 ((6.0,23.5),0.8,'room'),((6.0,25.5),0.8,'room'),((1.5,ycn),0.8,'room'),((4.0,ycn),0.8,'room'),
]
real_doors=[{"at":R(inv(p)),"width":w,"kind":kd} for p,w,kd in doors_design]
# stair door: nearest point on stair ring to design (7.3,12.5)
stair_ring=[r for r in core_rings if r[0]=='staircase'][0][2]
target=Point(inv((7.3,12.5)))
np=nearest_points(target, stair_ring.boundary)[1]
real_doors.append({"at":R((np.x,np.y)),"width":1.0,"kind":"room"})

print("=== ROOM AREAS ===")
for typ,u,a,pt in report:
    print(f"unit {u} {typ:10s} {a}")
print("=== UNIT NET ===")
for u in (0,1,2):
    tgt=[p['net_area'] for p in inp['programme'] if p['unit_index']==u][0]
    print(f"unit {u}: {unit_area[u]:.2f}  target {tgt}  diff {unit_area[u]-tgt:+.2f}")
print("corridor comp area:", round([c.area for c in comps if c.contains(Point(inv((6.4,12.0))))][0],2))
print("total free", round(free.area,2), "num comps", len(comps))

out={"facade":FAC,"walls":real_walls,"labels":real_labels,"doors":real_doors}
json.dump(out, open('/home/agent/work/layout.json','w'))
print("wrote layout.json with",len(real_walls),"walls",len(real_labels),"labels",len(real_doors),"doors")
