import json, math
from shapely.geometry import Polygon, LineString, MultiLineString, Point, MultiPolygon
from shapely.ops import unary_union
from framework import inp, toloc, toglob, OUT

FAC = 0.40
OUT_LOC = Polygon([toloc(p) for p in inp['outline']])
INNER = OUT_LOC.buffer(-FAC)
CORE_LOC = [Polygon([toloc(p) for p in c['polygon']]) for c in inp['cores']]
cores = unary_union(CORE_LOC)
AVAIL = INNER.difference(cores)
def rect(x0,y0,x1,y1):
    return Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def A(p): return p.intersection(AVAIL).area
L=0.57; B=0.57; T=15.775; R=41.82
sAe=11.068; sAt=8.875; sBe=28.762; sBw=27.391; sBb=6.864; sBl_t=7.472
upper_tab = rect(35.9,T,R,18.88)
lower_tab = rect(36.0,-2.54,R,B)

rooms=[]
def add(u,t,x0,y0,x1,y1): rooms.append((u,t,rect(x0,y0,x1,y1)))

# unit1 4.5: west full block
add(1,'living',L,11.0,4.2,T)
add(1,'bedroom',L,7.2,4.2,11.0)
add(1,'bedroom',L,3.4,4.2,7.2)
add(1,'bedroom',L,B,4.2,3.4)
add(1,'kitchen',4.2,12.6,8.43,T)
add(1,'corridor',4.2,B,6.36,9.0)
add(1,'corridor',4.2,9.0,8.43,12.6)
add(1,'bathroom',6.36,6.0,8.43,9.0)
add(1,'bathroom',6.36,4.683,8.43,6.0)
add(1,'storeroom',6.36,B,8.43,1.287)
# unit0 3.5: north_mid-west
add(0,'living',8.43,10.775,16.0,T)
add(0,'corridor',16.0,10.775,25.5,12.5)
add(0,'corridor',25.5,12.5,27.391,13.0)
add(0,'bedroom',16.0,12.5,21.0,T)
add(0,'bedroom',21.0,12.5,25.5,T)
add(0,'kitchen',25.5,13.0,27.391,T)
add(0,'bathroom',25.5,10.775,27.391,12.5)
# unit4 3.5: north_mid-east + stripN + Enorth + rsN + upper_tab
add(4,'corridor',25.5,10.775,R,12.5)
add(4,'living',25.5,12.5,31.0,T)
add(4,'bedroom',31.0,12.5,35.0,T)
add(4,'bedroom',35.0,12.5,39.121,T)
add(4,'kitchen',39.121,12.5,40.5,T)
add(4,'bathroom',40.5,12.5,R,T)
add(4,'storeroom',35.9,T,R,18.8)
# unit2 2.5: midSW
add(2,'corridor',sAe,7.0,15.0,sAt)
add(2,'living',sAe,B,15.0,7.0)
add(2,'bedroom',15.0,4.0,19.0,7.0)
add(2,'kitchen',15.0,B,19.0,4.0)
add(2,'bathroom',15.0,7.0,19.0,sAt)
# unit3 3.5: midSE + landstrip + Esouth-west
add(3,'living',19.0,B,24.0,sAt)
add(3,'corridor',24.0,8.0,28.762,sAt)
add(3,'bedroom',24.0,4.5,27.391,8.0)
add(3,'bedroom',24.0,B,27.391,4.5)
add(3,'kitchen',27.391,4.5,28.762,8.0)
add(3,'bathroom',27.391,B,28.762,4.5)
add(3,'storeroom',28.762,B,31.0,6.864)

corr = rect(11.068,sAt,sBe,10.775).union(rect(sBe,9.5,39.121,11.0))

def edges(poly):
    if isinstance(poly,MultiPolygon):
        for gg in poly.geoms: yield from edges(gg)
        return
    c=list(poly.exterior.coords)
    for i in range(len(c)-1): yield (c[i],c[i+1])
def segkey(a,b):
    a=(round(a[0],3),round(a[1],3)); b=(round(b[0],3),round(b[1],3))
    return tuple(sorted([a,b]))
seg_owners={}
for u,t,p in rooms:
    for a,b in edges(p): seg_owners.setdefault(segkey(a,b),set()).add(u)
corr_segs=set(segkey(a,b) for a,b in edges(corr))
core_segs=set()
for cp in CORE_LOC:
    for a,b in edges(cp): core_segs.add(segkey(a,b))
walls=[]; seen=set()
for u,t,p in rooms:
    for a,b in edges(p):
        k=segkey(a,b)
        if k in seen: continue
        seen.add(k)
        owners=seg_owners.get(k,set())
        if len(owners)>=2:
            walls.append(([list(a),list(b)],0.05))
        elif len(owners)==1:
            walls.append(([list(a),list(b)],0.12))
for a,b in edges(corr):
    k=segkey(a,b)
    if k in seen: continue
    seen.add(k)
    walls.append(([list(a),list(b)],0.12))

def g(p): return [round(x,2) for x in toglob(p)]
out_walls=[]
for (a,b),t in walls:
    ga,gb=g(a),g(b)
    if ga==gb: continue
    out_walls.append({"path":[ga,gb],"thickness":t})
labels=[]
for u,t,p in rooms:
    c=p.intersection(AVAIL).representative_point()
    labels.append({"at":g((c.x,c.y)),"type":t,"unit":u})
cc=corr.intersection(AVAIL).representative_point()
labels.append({"at":g((cc.x,cc.y)),"type":"corridor"})

def shared_mid(p1,p2):
    inter=p1.boundary.intersection(p2.boundary)
    if inter.is_empty: return None
    if isinstance(inter,MultiLineString): segs=list(inter.geoms)
    elif isinstance(inter,LineString): segs=[inter]
    else: return None
    segs=[s for s in segs if s.length>0.7]
    if not segs: return None
    s=max(segs,key=lambda x:x.length); m=s.interpolate(0.5,normalized=True)
    return (m.x,m.y)
doors=[]
unit_poly={u:unary_union([p for uu,t,p in rooms if uu==u]) for u in range(5)}
stair_cores=[CORE_LOC[i] for i,c in enumerate(inp['cores']) if c['type']=='staircase']
for u in range(5):
    m=shared_mid(unit_poly[u],corr)
    if m is None:
        for sc in stair_cores:
            m=shared_mid(unit_poly[u],sc)
            if m: break
    if m: doors.append({"at":g(m),"width":1.0,"kind":"entrance"})
# explicit entrances for units whose boundary match missed
have={tuple(d['at']) for d in doors if d['kind']=='entrance'}
def add_ent(loc):
    gg=g(loc)
    if tuple(gg) not in have:
        doors.append({"at":gg,"width":1.0,"kind":"entrance"}); have.add(tuple(gg))
add_ent((8.43,6.5))     # unit1 -> staircase A
add_ent((27.0,10.775))  # unit4 -> public corridor
for i in range(len(rooms)):
    for j in range(i+1,len(rooms)):
        u1,t1,p1=rooms[i]; u2,t2,p2=rooms[j]
        if u1!=u2: continue
        if 'corridor' in (t1,t2) or 'living' in (t1,t2):
            m=shared_mid(p1,p2)
            if m: doors.append({"at":g(m),"width":0.85,"kind":"room"})

layout={"facade":FAC,"walls":out_walls,"labels":labels,"doors":doors}
json.dump(layout,open('/home/agent/work/layout.json','w'))
print("rooms",len(rooms),"walls",len(out_walls),"doors",len(doors))
for u in range(5):
    print("unit",u,"gross~",round(sum(A(p) for uu,t,p in rooms if uu==u),1))
