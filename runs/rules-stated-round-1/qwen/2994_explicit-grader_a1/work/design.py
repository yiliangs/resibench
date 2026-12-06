import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

inp = {"outline": [[1.75, 8.63], [1.73, 8.67], [1.52, 9.05], [2.78, 9.75], [4.85, 10.88], [5.35, 11.16], [5.58, 11.28], [9.92, 13.68], [11.92, 14.61], [12.24, 14.76], [13.31, 15.26], [16.61, 16.8], [16.9, 16.93], [20.71, 18.71], [24.69, 20.56], [24.83, 20.62], [25.13, 20.76], [26.77, 21.52], [29.7, 22.89], [29.88, 22.5], [31.67, 23.34], [33.77, 18.84], [35.29, 15.57], [33.49, 14.73], [33.67, 14.35], [29.23, 12.28], [17.58, 6.86], [16.07, 6.15], [13.98, 5.18], [13.97, 5.18], [7.03, 1.36], [5.54, 0.53], [5.32, 0.93], [3.58, 0.0], [1.86, 3.69], [0.0, 7.69]],
"cores": [[[13.67, 5.51], [12.89, 7.18], [12.94, 7.21], [13.72, 5.55], [13.7, 5.54], [13.7, 5.53]],
[[12.69, 14.48], [16.29, 6.74], [13.95, 5.66], [10.35, 13.4]],
[[17.61, 16.78], [17.67, 16.81], [18.39, 15.27], [18.32, 15.25]],
[[26.14, 20.74], [26.33, 20.33], [25.89, 20.12], [25.69, 20.54]],
[[6.09, 10.53], [5.85, 10.93], [6.22, 11.13], [6.41, 10.72]],
[[15.7, 8.76], [16.58, 6.88], [16.52, 6.85], [15.65, 8.74]],
[[15.95, 13.8], [15.91, 13.88], [18.26, 14.97], [18.3, 14.89]],
[[10.24, 12.83], [10.16, 12.79], [9.97, 13.2], [10.12, 13.28], [10.31, 12.86]],
[[18.91, 15.37], [18.98, 15.21], [18.45, 14.96], [18.38, 15.13]]]}

v = np.array([3.6, -7.74]); u = np.array([-v[1], v[0]]); u = u/np.linalg.norm(u)
n = np.array([-u[1], u[0]])
def L(p): p=np.array(p); return (float(p@u), float(p@n))
def G(p): q=p[0]*u+p[1]*n; return [round(float(q[0]),2), round(float(q[1]),2)]

outline = Polygon(inp["outline"])
outline_l = Polygon([L(p) for p in inp["outline"]])
cores_l = [Polygon([L(p) for p in c]) for c in inp["cores"]]
FAC = 0.3
interior = outline_l.buffer(-FAC, join_style=2)

# walls in local coords: (name, (u1,v1),(u2,v2), thickness)
W = []
def w(name, p1, p2, t): W.append((name, p1, p2, t))
# core / landing
w("core_w_s", (14.82,-1.19),(14.82,5.075),0.44)
w("s8_w", (14.5,7.25),(14.5,8.22),0.15)
w("s8_s", (14.5,7.25),(15.04,7.25),0.15)
w("strip_n", (14.425,7.85),(17.79,7.85),0.14)
w("strip_s", (14.82,-0.825),(17.79,-0.825),0.13)
w("core_e_s", (17.79,-1.19),(17.79,1.4),0.36)
w("u1_w", (19.3,-1.19),(19.3,8.22),0.15)
# unit 0
w("u0_W1", (8.3,-1.7),(8.3,8.0),0.15)
w("u0_H1", (3.24,4.075),(8.3,4.075),0.15)
w("u0_hall_s", (10.9,3.125),(14.82,3.125),0.15)
w("u0_kit_open", (8.3,3.125),(10.9,3.125),0.0)
w("u0_kit_e", (10.975,-1.5),(10.975,3.125),0.15)
w("u0_bath_st", (10.975,1.525),(14.82,1.525),0.15)
w("u0_hall_n1", (8.3,5.075),(9.5,5.075),0.15)
w("u0_din_open", (9.5,5.075),(10.4,5.075),0.0)
w("u0_hall_n2", (10.4,5.075),(14.82,5.075),0.15)
w("u0_din_e", (10.4,5.075),(10.4,8.0),0.15)
w("u0_S5w", (9.85,6.9),(9.85,8.0),0.15)
w("u0_S5s", (9.85,6.9),(10.4,6.9),0.15)
# unit 1
w("u1_shaftH", (19.3,5.88),(23.85,5.88),0.36)
w("u1_shaftV", (23.075,5.88),(23.075,8.22),0.36)
w("u1_pock_e", (23.85,4.775),(23.85,8.22),0.15)
w("u1_hall_n", (23.85,4.775),(33.45,4.775),0.15)
w("u1_hall_s", (19.3,3.225),(33.45,3.225),0.15)
w("u1_AB", (23.625,-1.19),(23.625,3.225),0.15)
w("u1_BC", (27.325,-1.19),(27.325,3.225),0.15)
w("u1_Cl", (31.025,-1.19),(31.025,3.225),0.15)
w("u1_Db2", (27.675,4.775),(27.675,8.22),0.15)
w("u1_b2k", (29.775,4.775),(29.775,8.22),0.15)
w("u1_kl", (33.375,4.775),(33.375,8.22),0.15)
w("u1_hall_e_open", (33.45,3.225),(33.45,4.775),0.0)
w("u1_S4a", (31.85,7.2),(31.85,8.22),0.15)
w("u1_S4b", (32.56,7.2),(32.56,8.22),0.15)
w("u1_S4c", (31.85,7.2),(32.56,7.2),0.15)

# doors: (name, wallname, position along wall (local point), width, kind, unit)
D = [
 ("e0","u0_hall_n2",(13.2,5.075),1.0,"entrance",0),
 ("liv","u0_W1",(8.3,3.6),0.8,"room",0),
 ("bed","u0_W1",(8.3,4.55),0.8,"room",0),
 ("bath","u0_hall_s",(11.5,3.125),0.8,"room",0),
 ("stor","u0_kit_e",(10.975,0.5),0.8,"room",0),
 ("e1","u1_w",(19.3,4.0),1.0,"entrance",1),
 ("bA","u1_hall_s",(21.7,3.225),0.8,"room",1),
 ("bB","u1_hall_s",(25.4,3.225),0.8,"room",1),
 ("bC","u1_hall_s",(29.1,3.225),0.8,"room",1),
 ("bD","u1_hall_n",(25.7,4.775),0.8,"room",1),
 ("b1","u1_shaftH",(19.82,5.88),0.8,"room",1),
 ("b2","u1_hall_n",(28.7,4.775),0.8,"room",1),
 ("kit","u1_hall_n",(31.0,4.775),0.8,"room",1),
]

labels = [
 ((5.5,1.5),"living",0), ((5.5,5.8),"bedroom",0), ((9.6,1.0),"kitchen",0),
 ((12.5,4.1),"corridor",0), ((12.8,2.3),"bathroom",0), ((12.8,0.3),"storeroom",0),
 ((9.7,6.3),"dining",0), ((12.5,6.3),"corridor",None),
 ((21.7,1.0),"bedroom",1), ((25.4,1.0),"bedroom",1), ((29.1,1.0),"bedroom",1),
 ((25.7,6.4),"bedroom",1), ((21.4,7.0),"bathroom",1), ((28.7,6.4),"bathroom",1),
 ((31.0,6.0),"kitchen",1), ((26.0,4.0),"corridor",1), ((35.5,2.0),"living",1),
 ((18.7,4.5),"corridor",None),
]

def clip_seg(p1,p2):
    line = LineString([p1,p2])
    inter = line.intersection(outline_l)
    if inter.is_empty: return None
    if inter.geom_type=="LineString": return list(inter.coords)
    if inter.geom_type=="MultiLineString":
        segs=sorted(inter.geoms,key=lambda g:g.length,reverse=True)
        return list(segs[0].coords)
    return None

wall_solids=[]; wall_paths=[]
for name,p1,p2,t in W:
    cp = clip_seg(p1,p2)
    if cp is None: print("WARN wall outside outline",name); continue
    wall_paths.append((name,cp,t))
    if t>0:
        sol = LineString(cp).buffer(t/2, cap_style=2)
        wall_solids.append((name,sol))

# door openings subtracted from wall solids
door_rects={}
wmap={name:(p1,p2,t) for name,p1,p2,t in W}
for dn,wn,pos,wd,kind,un in D:
    p1,p2,t = wmap[wn]
    vert = abs(p1[0]-p2[0])<1e-9
    if vert: r = box(pos[0]-t/2-0.01, pos[1]-wd/2, pos[0]+t/2+0.01, pos[1]+wd/2)
    else: r = box(pos[0]-wd/2, pos[1]-t/2-0.01, pos[0]+wd/2, pos[1]+t/2+0.01)
    door_rects[dn]=r
walls_union = unary_union([s for _,s in wall_solids])
walls_open = walls_union
for dn,wn,pos,wd,kind,un in D:
    walls_open = walls_open.difference(door_rects[dn])

free = interior.difference(walls_union).difference(unary_union(cores_l))
# split by zero-thickness walls (tiny buffer)
zeros=[LineString(cp).buffer(0.002,cap_style=2) for name,cp,t in wall_paths if t==0]
if zeros: free = free.difference(unary_union(zeros))
spaces=[g for g in (free.geoms if free.geom_type=="MultiPolygon" else [free]) if g.area>0.01]

print("n spaces",len(spaces))
net={0:0.0,1:0.0}; corr=0.0; used=0.0
report=[]
for sp in spaces:
    lab=None
    for pt,ty,un in labels:
        if sp.contains(Point(pt)): lab=(ty,un); break
    if lab is None:
        report.append(("UNUSED",round(sp.area,2),sp.centroid.coords[0]))
    else:
        ty,un=lab
        report.append((ty,un,round(sp.area,2)))
        if ty=="corridor" and un is None: corr+=sp.area
        elif un is not None: net[un]+=sp.area
    used+=sp.area
for r in sorted(report,key=str): print(r)
print("net unit0 %.2f (target 73, 65.7..80.3)"%net[0])
print("net unit1 %.2f (target 144, 129.6..158.4)"%net[1])
print("public corridor %.2f (max %.2f)"%(corr,0.087*329.15))
facband = outline_l.area - interior.area
corea = unary_union(cores_l).area
walla = walls_union.intersection(interior).area
unused = interior.area - used - walla + walls_union.difference(interior).area*0
print("interior %.2f facade %.2f cores %.2f walls(interior) %.2f spaces %.2f"%(interior.area,facband,corea,walla,used))
unclaimed = interior.difference(unary_union(spaces)).difference(walls_union).difference(unary_union(cores_l))
print("unused inside interior %.2f"%unclaimed.area)
unused_spaces = sum(sp.area for sp in spaces if not any(sp.contains(Point(pt)) for pt,_,_ in labels))
facband_geom = outline_l.difference(interior)
notcov = outline_l.difference(unary_union(spaces+[walls_union,unary_union(cores_l),facband_geom]))
print("UNUSED spaces total %.2f ; total uncovered %.2f (%.2f%%)"%(unused_spaces,notcov.area,100*notcov.area/outline_l.area))
tot_cover = used + walla + corea + facband
print("coverage approx %.2f / %.2f = %.3f"%(tot_cover,outline_l.area,tot_cover/outline_l.area))

# connectivity per unit through doors/openings
for un in (0,1):
    parts=[sp for sp in spaces for pt,ty,u2 in labels if u2==un and sp.contains(Point(pt))]
    reg=unary_union(parts)
    for dn,wn,pos,wd,kind,u2 in D:
        if u2==un: reg=unary_union([reg,door_rects[dn]])
    for name,cp,t in wall_paths:
        if t==0: reg=unary_union([reg,LineString(cp).buffer(0.01,cap_style=2)])
    big=[g for g in (reg.geoms if reg.geom_type!="Polygon" else [reg]) if g.area>0.1]
    print("unit",un,"connected:",len(big)==1, "parts:",len(big))

# emit JSON
out={"facade":FAC,"walls":[],"labels":[],"doors":[]}
for name,cp,t in wall_paths:
    out["walls"].append({"path":[G(p) for p in cp],"thickness":t})
for pt,ty,un in labels:
    d={"at":G(pt),"type":ty}
    if un is not None: d["unit"]=un
    out["labels"].append(d)
for dn,wn,pos,wd,kind,un in D:
    out["doors"].append({"at":G(pos),"width":wd,"kind":kind})
json.dump(out,open("/home/agent/work/layout.json","w"))
print("wrote layout.json")
