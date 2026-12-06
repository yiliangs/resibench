import json, math
from shapely.geometry import Polygon, box, LineString, Point, MultiLineString, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity
from geom import O, C, DATA, rot, ANG

FAC = 0.3
inner = O.buffer(-FAC, join_style=2)
cores_u = unary_union(C)
core_list = C
def R(u0,v0,u1,v1): return box(u0,v0,u1,v1)

rooms = {}; open_pairs = set(); rid = 0; room_index = {}
def add(unit, typ, poly):
    global rid
    rooms.setdefault(unit, []).append([typ, poly, rid])
    room_index[(unit, len(rooms[unit])-1)] = rid; rid += 1
def op(a,b): open_pairs.add(frozenset([room_index[a],room_index[b]]))

# ===== UNIT 0 (4.5,101) =====  (shared edges)
add(0,'bedroom', R(-0.42,11.47,4.32,14.18).union(R(-0.42,14.18,1.31,14.49)))  #0 bed1
add(0,'bedroom', R(-0.42,2.61,3.66,6.86))           #1 bed2
add(0,'bedroom', R(-0.42,6.86,3.66,11.47))          #2 bed3
add(0,'corridor',R(3.66,5.94,5.66,11.47))           #3 hall
add(0,'living',  R(3.66,2.61,10.8,5.94))            #4 living
add(0,'bathroom',R(5.66,5.94,7.66,8.44))            #5 bath1
add(0,'bathroom',R(7.66,5.94,10.8,8.44))            #6 bath2
add(0,'kitchen', R(5.66,8.44,10.8,11.47))           #7 kitchen (shaft S1 sealed by core ring)
op((0,3),(0,4))
# ===== UNIT 3 (2.5,53) =====
add(3,'bathroom',R(10.8,2.61,12.5,4.5))             #0 bath
add(3,'living',  R(10.8,2.61,16.36,7.06).difference(R(10.8,2.61,12.5,4.5)))  #1 living
add(3,'corridor',R(10.8,7.06,13.01,11.47).union(R(11.6,11.47,13.01,14.5)))   #2 hall
add(3,'bedroom', R(13.01,7.06,16.36,11.47))         #3 bed
add(3,'kitchen', R(13.01,11.47,16.36,14.5))         #4 kitchen
op((3,1),(3,2))
# ===== UNIT 5 (2.5,53) =====
add(5,'living',  R(1.31,14.18,5.06,19.06))          #0
add(5,'bedroom', R(5.06,14.18,7.9,19.06))           #1
add(5,'kitchen', R(1.31,19.06,4.06,22.6))           #2
add(5,'corridor',R(4.06,19.06,5.66,22.6))           #3
add(5,'bathroom',R(5.66,19.06,7.9,22.6))            #4
op((5,0),(5,2)); op((5,0),(5,3))
# ===== UNIT 2 (3.5,65) =====
add(2,'bathroom',R(12.5,14.5,14.73,16.5))           #0
add(2,'living',  R(9.2,14.5,14.73,18.66).difference(R(12.5,14.5,14.73,16.5)))  #1
add(2,'corridor',R(9.2,18.66,10.46,29.5))           #2 hall
add(2,'bedroom', R(10.46,18.66,14.73,22.6))         #3 bed1
add(2,'kitchen', R(10.46,22.6,13.0,26.06))          #4
add(2,'bedroom', R(10.46,26.06,13.0,31.2))          #5 bed2
add(2,'storeroom',R(9.2,29.5,10.46,31.2))           #6 store
op((2,1),(2,2)); op((2,2),(2,4))
# ===== UNIT 1 (4.5,101) =====
add(1,'living',  R(0.2,22.6,4.06,26.26))            #0
add(1,'bedroom', R(0.2,26.26,4.06,29.66))           #1 bed2
add(1,'bedroom', R(0.2,29.66,4.06,33.06))           #2 bed3
add(1,'bedroom', R(0.2,33.06,4.06,36.32))           #3 bed4
add(1,'corridor',R(4.06,22.6,5.48,36.32))           #4 hall
add(1,'kitchen', R(5.48,22.6,7.9,26.26))            #5
add(1,'bathroom',R(5.48,26.26,7.9,30.06))           #6 bath1
add(1,'bathroom',R(5.48,30.06,7.9,33.06))           #7 bath2
add(1,'storeroom',R(5.48,33.06,7.9,36.32))          #8 store S3
op((1,0),(1,4))
# ===== UNIT 6 (4.5,93) =====
add(6,'living',  R(0.2,40.13,4.66,45.06))           #0
add(6,'kitchen', R(4.66,40.13,8.4,45.06))           #1
add(6,'bedroom', R(0.2,45.06,4.06,48.44))           #2 bed2
add(6,'bedroom', R(0.2,48.44,4.06,52.75))           #3 bed3
add(6,'bedroom', R(5.26,48.44,8.4,52.75))           #4 bed4
add(6,'corridor',R(4.06,45.06,5.26,52.75))          #5 hall
add(6,'bathroom',R(5.26,45.06,8.4,46.76))           #6 bath1
add(6,'bathroom',R(5.26,46.76,8.4,48.44))           #7 bath2
add(6,'storeroom',R(6.03,38.83,8.4,40.13))          #8 store2 ext (shaft S4 stays in kitchen)
op((6,0),(6,1)); op((6,0),(6,5))
# ===== UNIT 4 (3.5,65) =====
add(4,'kitchen', R(8.4,48.0,10.06,50.6))            #0
add(4,'living',  R(8.4,48.0,13.0,52.75).difference(R(8.4,48.0,10.06,50.6)))  #1
add(4,'bedroom', R(10.06,43.44,13.0,47.94))         #2 bed1
add(4,'bedroom', R(10.06,38.83,13.0,43.44))         #3 bed2
add(4,'corridor',R(8.4,38.83,10.06,47.94).union(R(9.2,34.8,10.06,38.83)))   #4 hall
add(4,'bathroom',R(10.06,34.8,13.0,38.71))          #5
op((4,0),(4,1)); op((4,1),(4,4))

corr_main = R(7.9,14.18,9.2,38.83).union(R(9.2,31.2,13.0,34.8)).union(R(6.03,36.32,7.9,38.83))
corr_north = R(0.2,38.83,6.03,40.13)
corr = corr_main.union(corr_north)

allrooms = [(u,t,p,g) for u,lst in rooms.items() for t,p,g in lst]
spaces = allrooms + [(None,'corridor',corr_main,-1),(None,'corridor',corr_north,-2)]

def wall_t(g1,g2,u1,u2):
    if frozenset([g1,g2]) in open_pairs: return 0.0
    if u1 is None or u2 is None: return 0.2
    return 0.2 if u1!=u2 else 0.12

def net_area(poly, gid, unit):
    g = poly.intersection(inner).difference(cores_u); a = g.area
    b = poly.boundary
    for (u2,t2,p2,gid2) in spaces:
        if gid2==gid: continue
        L = b.intersection(p2.boundary).length
        if L>1e-6: a -= wall_t(gid,gid2,unit,u2)/2*L
    for c in core_list:
        L = b.intersection(c.boundary).length
        if L>1e-6: a -= 0.1*L
    return a

targets={0:101,1:101,2:65,3:53,4:65,5:53,6:93}
unitnet={u:0 for u in rooms}
for u,t,p,g in allrooms: unitnet[u]+=net_area(p,g,u)
print("UNIT NET")
for u in sorted(rooms):
    tt=targets[u]; n=unitnet[u]
    print(f"  u{u}: {n:6.2f} [{tt*.9:.1f},{tt*1.1:.1f}] {'OK' if tt*.9<=n<=tt*1.1 else 'FAIL'}")
bad=[]
for u,t,p,g in allrooms:
    n=net_area(p,g,u)
    if t in('bedroom','living') and n<10: bad.append((u,t,round(n,2)))
    if t=='kitchen' and n<3.2: bad.append((u,t,round(n,2)))
    if t=='bathroom' and n<1.2: bad.append((u,t,round(n,2)))
print("small rooms:", bad)
# overlap check between units
ov=[]
for i in range(len(allrooms)):
    for j in range(i+1,len(allrooms)):
        u1,_,p1,_=allrooms[i]; u2,_,p2,_=allrooms[j]
        if u1!=u2:
            a=p1.intersection(p2).area
            if a>0.05: ov.append((u1,u2,round(a,2)))
print("unit overlaps:", ov)
print("corridor net", corr.intersection(inner).difference(cores_u).area, "budget", .087*690.55)

# ---- walls: emit each space boundary edge with thickness by what lies across it ----
open_pairs.clear()   # enclose every room with a real wall + door (robust labelling)
walls=[]
def segs(geom):
    out=[]
    if geom.is_empty: return out
    if geom.geom_type=='LineString': out.append(geom)
    elif geom.geom_type=='MultiLineString': out.extend(geom.geoms)
    elif geom.geom_type=='GeometryCollection':
        for gg in geom.geoms: out.extend(segs(gg))
    return out
def other_space(pt):
    for (u,t,p,g) in spaces:
        if p.contains(pt): return (u,g)
    return (None,None)
seen=set()
for (u,t,poly,gid) in spaces:
    rings=[poly.exterior]+list(poly.interiors)
    for ring in rings:
        cs=list(ring.coords)
        for k in range(len(cs)-1):
            A=cs[k]; B=cs[k+1]
            L=math.hypot(B[0]-A[0],B[1]-A[1])
            if L<0.05: continue
            M=((A[0]+B[0])/2,(A[1]+B[1])/2)
            nx,ny=(B[1]-A[1])/L,-(B[0]-A[0])/L
            s1=Point(M[0]+nx*0.02,M[1]+ny*0.02); s2=Point(M[0]-nx*0.02,M[1]-ny*0.02)
            outpt = s1 if not poly.contains(s1) else s2
            if not O.contains(outpt):
                continue  # facade edge
            if cores_u.contains(outpt):
                th=0.2
            else:
                ou,og=other_space(outpt)
                if og==gid or og is None:
                    # across is same space or another corridor piece
                    if u is None and ou is None: continue
                    if og==gid: continue
                    th=0.2
                else:
                    th=wall_t(gid,og,u,ou)
            key=tuple(sorted([tuple(round(c,3) for c in A),tuple(round(c,3) for c in B)]))+(round(th,3),)
            if key in seen: continue
            seen.add(key)
            walls.append(([list(A),list(B)],th))

wallband=unary_union([LineString(p).buffer(t/2,cap_style=2) for p,t in walls if t>0])
claimed=unary_union([p for _,_,p,_ in spaces]).intersection(O)
covered=unary_union([claimed,cores_u,wallband]).intersection(O)
print("coverage %",round(100*covered.area/O.area,2),"unused",round(O.area-covered.area,2))
for g in (O.difference(covered).geoms if O.difference(covered).geom_type=='MultiPolygon' else [O.difference(covered)]):
    if g.area>0.2: print("  unused",round(g.area,2),[round(v,2) for v in g.bounds])

doors=[
 (4.8,11.47,0.95,'entrance'),(11.6,12.5,0.95,'entrance'),(4.5,14.18,0.95,'entrance'),
 (9.2,16.0,0.95,'entrance'),(4.8,36.32,0.95,'entrance'),(3.0,40.13,0.95,'entrance'),(9.2,38.0,0.95,'entrance'),
 (3.66,6.4,0.85,'room'),(3.66,9.0,0.85,'room'),(4.0,11.47,0.85,'room'),(5.66,7.2,0.85,'room'),
 (7.66,7.2,0.85,'room'),(5.66,9.8,0.85,'room'),
 (13.01,10.5,0.85,'room'),(13.01,12.5,0.85,'room'),(11.6,4.5,0.85,'room'),
 (5.06,16.5,0.85,'room'),(5.66,20.5,0.85,'room'),(5.3,19.06,0.85,'room'),
 (10.46,20.5,0.85,'room'),(10.46,28.5,0.85,'room'),(12.5,15.5,0.85,'room'),
 (4.06,27.9,0.85,'room'),(4.06,31.3,0.85,'room'),(4.06,34.7,0.85,'room'),(5.48,24.4,0.85,'room'),
 (5.48,28.0,0.85,'room'),(5.48,31.5,0.85,'room'),(5.48,34.7,0.85,'room'),
 (4.06,46.7,0.85,'room'),(4.06,51.5,0.85,'room'),(5.26,51.5,0.85,'room'),(5.26,45.9,0.85,'room'),
 (5.26,47.6,0.85,'room'),(7.0,40.13,0.85,'room'),(9.8,29.5,0.85,'room'),
 (10.06,41.0,0.85,'room'),(10.06,45.7,0.85,'room'),(10.06,36.5,0.85,'room'),
 (3.0,38.83,1.2,'room'),(6.03,37.5,1.2,'room'),(8.55,14.18,1.2,'room'),
 (4.6,5.94,0.85,'room'),(11.9,7.06,0.85,'room'),(2.6,19.06,0.85,'room'),(4.56,19.06,0.85,'room'),
 (9.8,18.66,0.85,'room'),(10.46,24.3,0.85,'room'),(4.06,24.4,0.85,'room'),
 (4.66,42.5,0.85,'room'),(4.36,45.06,0.85,'room'),(10.06,49.1,0.85,'room'),(9.2,47.94,0.85,'room'),
]
labels=[]
for u,t,p,g in allrooms:
    netp=p.intersection(inner).difference(cores_u)
    er=netp.buffer(-0.17)
    pt = er.representative_point() if not er.is_empty else netp.representative_point()
    labels.append((pt.x,pt.y,t,u))
labels.append((8.55,26.0,'corridor',None))
labels.append((3.0,39.48,'corridor',None))

def back(x,y):
    p=affinity.rotate(Point(x,y),-ANG,origin=(0,0)); return [round(p.x,2),round(p.y,2)]
out={"facade":FAC,"walls":[],"labels":[],"doors":[]}
for p,t in walls: out["walls"].append({"path":[back(x,y) for x,y in p],"thickness":round(t,2)})
for x,y,t,u in labels:
    d={"at":back(x,y),"type":t}
    if u is not None: d["unit"]=u
    out["labels"].append(d)
for x,y,w,k in doors: out["doors"].append({"at":back(x,y),"width":w,"kind":k})
json.dump(out,open('/home/agent/work/layout.json','w'))
print("walls",len(out['walls']),"labels",len(out['labels']),"doors",len(out['doors']),"-> layout.json")
