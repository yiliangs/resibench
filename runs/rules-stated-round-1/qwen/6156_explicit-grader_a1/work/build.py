import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union

inp = json.loads(open('input.json').read())
TH = 6.9
def rot(p):
    a=math.radians(-TH); return (p[0]*math.cos(a)-p[1]*math.sin(a), p[0]*math.sin(a)+p[1]*math.cos(a))
def inv(p):
    a=math.radians(TH); return (p[0]*math.cos(a)-p[1]*math.sin(a), p[0]*math.sin(a)+p[1]*math.cos(a))
P = Polygon([rot(p) for p in inp['outline']])
cores = [Polygon([rot(p) for p in c['polygon']]) for c in inp['cores']]
FAC = 0.3
interior = P.buffer(-FAC, join_style=2)
free = interior.difference(unary_union(cores))

W=[]; L=[]; D=[]
def _ext(pt, toward):
    # march from pt away from 'toward' until outside outline
    dx=pt[0]-toward[0]; dy=pt[1]-toward[1]; n=math.hypot(dx,dy)
    dx/=n; dy/=n
    q=pt
    for i in range(1,60):
        q=(pt[0]+dx*0.1*i, pt[1]+dy*0.1*i)
        if not P.contains(Point(q)): break
    return q
def wall(pts,t,e0=False,e1=False):
    pts=list(pts)
    if e0: pts[0]=_ext(pts[0],pts[1])
    if e1: pts[-1]=_ext(pts[-1],pts[-2])
    W.append((pts,t))
def lab(x,y,typ,unit=None): L.append((x,y,typ,unit))
def door(x,y,w,kind): D.append((x,y,w,kind))

# ================= UNIT 3 (bottom, 4.5) =================
wall([(15.01,9.0),(23.6,9.0)],0.2,False,True); door(18.0,9.0,1.0,'entrance')  # u3 top east (vs landing)
wall([(15.0,-1.4),(15.0,3.8)],0.12,True)          # bedC | mid
wall([(18.6,0.6),(18.6,9.0)],0.12,True)           # mid | east col
wall([(16.8,1.2),(16.8,3.8)],0.12)                # kitchen | bath1
wall([(11.0,3.8),(18.6,3.8)],0.12,True)           # living | below
wall([(18.6,6.0),(23.6,6.0)],0.12,False,True)     # bedA | bedB
wall([(18.6,2.6),(23.6,2.6)],0.12,False,True)     # bedB | bath2
wall([(15.0,1.2),(18.6,1.2)],0.12)                # storeroom top
wall([(18.6,0.7),(23.6,0.7)],0.12,False,True)     # bath2 bottom (seal step)
door(13.0,3.8,0.9,'room')   # living->bedC
door(15.9,3.8,0.9,'room')   # living->kitchen
door(17.7,3.8,0.8,'room')   # living->bath1
door(18.6,7.8,0.9,'room')   # living->bedA
door(18.6,5.0,0.9,'room')   # living->bedB
door(20.9,2.6,0.8,'room')   # bedB->bath2
door(15.9,1.2,0.8,'room')   # kitchen->storeroom
lab(14.0,6.5,'living',3); lab(13.0,1.8,'bedroom',3)
lab(15.9,2.5,'kitchen',3); lab(17.7,2.5,'bathroom',3); lab(15.9,0.3,'storeroom',3)
lab(20.9,7.8,'bedroom',3); lab(20.9,4.3,'bedroom',3); lab(20.9,1.9,'bathroom',3)

# ================= landing (public) x15.01..23.2 y9.0..10.4 =================
lab(18.0,9.7,'corridor')
wall([(11.0,10.4),(15.01,10.4)],0.2,True)   # u3 | u1 strip
wall([(15.01,9.0),(15.01,10.4)],0.2)        # u3 strip | landing
# landing open to stair2 south face (escape route)

# ================= UNIT 1 (lower middle, 3.5) =================
wall([(9.0,20.1),(17.5,20.1)],0.2,True)                 # u1 | u2
wall([(19.95,12.74),(19.95,20.0),(17.5,20.0),(17.5,29.68)],0.2)  # corridor west
wall([(15.01,12.74),(19.95,12.74)],0.2)                  # u1 | stair2 north
wall([(15.01,10.4),(15.01,12.74)],0.2)                   # strip | stair2 west
door(19.95,16.0,1.0,'entrance')
wall([(9.0,14.3),(17.5,14.3)],0.12,True)                 # living | bed2/bath
wall([(9.0,17.5),(15.2,17.5)],0.12,True)                 # living | bed1
wall([(15.2,17.5),(15.2,20.1)],0.12)                     # bed1 | kitchen
wall([(17.5,12.74),(17.5,17.5)],0.12)                    # hall | living/bath
wall([(15.01,12.74),(15.01,14.3)],0.12)                  # bed2 | bath
wall([(15.2,17.5),(19.95,17.5)],0.12)                    # hall/living | kitchen
door(17.5,16.0,0.9,'room')   # hall->living
door(11.0,17.5,0.9,'room')   # living->bed1
door(11.0,14.3,0.9,'room')   # living->bed2
door(17.5,13.5,0.8,'room')   # hall->bath
door(18.5,17.5,0.9,'room')   # hall->kitchen
lab(12.0,15.9,'living',1); lab(11.5,18.8,'bedroom',1); lab(11.5,12.5,'bedroom',1)
lab(18.7,15.0,'corridor',1); lab(16.2,13.5,'bathroom',1); lab(17.5,18.8,'kitchen',1)

# ================= UNIT 2 (upper middle, 3.5) =================
wall([(6.0,29.0),(10.81,29.0)],0.2,True)                 # u2 | u0 (living/bed2)
wall([(10.81,29.0),(10.81,29.68)],0.2)                   # u2 | u0
wall([(10.81,29.68),(17.5,29.68)],0.2)                   # u2 | stair1 south
door(17.5,25.0,1.0,'entrance')
wall([(12.5,20.1),(12.5,29.68)],0.12)                    # west col | hall/bath
wall([(6.0,23.6),(12.5,23.6)],0.12,True)                 # living | bed1
wall([(6.0,26.6),(12.5,26.6)],0.12,True)                 # bed1 | bed2
wall([(12.5,22.6),(15.0,22.6)],0.12)                     # bath | hall
wall([(15.0,20.1),(15.0,22.6)],0.12)                     # bath | hall lower
wall([(13.4,27.0),(17.5,27.0)],0.12)                     # hall | kitchen
wall([(13.4,27.0),(13.4,29.68)],0.12)                    # hall | kitchen
door(12.5,23.0,0.9,'room')   # hall->living
door(10.0,23.6,0.9,'room')   # living->bed1
door(12.5,28.3,0.9,'room')   # hall->bed2
door(13.7,22.6,0.8,'room')   # hall->bath
door(13.4,28.3,0.9,'room')   # hall->kitchen
lab(10.0,22.0,'living',2); lab(9.5,25.0,'bedroom',2); lab(9.5,28.0,'bedroom',2)
lab(15.0,24.5,'corridor',2); lab(13.7,21.4,'bathroom',2); lab(15.5,28.3,'kitchen',2)

# ================= UNIT 0 (top, 4.5) =================
wall([(10.81,29.68),(10.81,32.05)],0.2)                  # u0 | stair1 west
wall([(10.81,32.05),(17.4,32.05)],0.2,False,True)        # u0 | stair1 north
door(10.81,30.8,1.0,'entrance')
wall([(5.0,33.6),(11.3,33.6)],0.12,True)                 # living | bed1/bath2
wall([(10.0,33.6),(10.0,40.6)],0.12,False,True)          # west col | hall
wall([(12.0,33.6),(12.0,40.6)],0.12,False,True)          # hall | east col
wall([(5.0,36.5),(10.0,36.5)],0.12,True)                 # bed1 | bed3
wall([(12.0,35.5),(17.4,35.5)],0.12,False,True)          # kitchen | bath1
wall([(12.0,36.9),(17.4,36.9)],0.12,False,True)          # bath1 | bed2
wall([(10.0,34.9),(11.3,34.9)],0.12)                     # bath2 | hall
wall([(11.3,33.6),(11.3,34.9)],0.12)                     # bath2 | hall
wall([(12.0,33.6),(17.4,33.6)],0.0)                      # living open kitchen
wall([(11.3,33.6),(12.0,33.6)],0.0)                      # living open hall
door(10.0,35.5,0.9,'room')   # hall->bed1
door(10.0,38.0,0.9,'room')   # hall->bed3
door(12.0,38.3,0.9,'room')   # hall->bed2
door(12.0,36.3,0.8,'room')   # hall->bath1
door(11.3,34.2,0.8,'room')   # hall->bath2
lab(7.5,31.0,'living',0); lab(10.6,34.2,'bathroom',0)
lab(7.5,35.0,'bedroom',0); lab(7.5,38.0,'bedroom',0)
lab(11.0,37.0,'corridor',0); lab(14.5,38.3,'bedroom',0)
lab(14.5,34.8,'kitchen',0); lab(14.5,36.3,'bathroom',0)
# public corridor label
lab(19.7,25.0,'corridor')

# shaft wall inside u3
wall([(16.7,1.5),(17.1,1.5),(17.1,3.5),(16.7,3.5),(16.7,1.5)],0.12)

# ---------- local check ----------
wb=[LineString(pts).buffer(max(t/2,0.003), cap_style=2, join_style=2) for pts,t in W]
rooms = free.difference(unary_union(wb))
comps = list(rooms.geoms) if rooms.geom_type=='MultiPolygon' else [rooms]
net={}; rows=[]
for x,y,typ,u in L:
    pt=Point(x,y); found=None
    for comp in comps:
        if comp.contains(pt): found=comp; break
    if found is None:
        print("!! LABEL FLOATING", x,y,typ,u); continue
    a=found.area; rows.append((typ,u,round(a,2)))
    if u is not None and typ!='balcony': net[u]=net.get(u,0)+a
print("components",len(comps),"labels",len(L))
for u in sorted(net): print("unit",u,"net",round(net[u],2))
for r in rows: print(r)
unlab=[c for c in comps if not any(Point(x,y).within(c) for x,y,_,_ in L)]
print("unlabelled comps:", [(round(c.area,2),tuple(round(v,1) for v in c.bounds)) for c in unlab])

def r2(p): return [round(v,2) for v in inv(p)]
out={"facade":FAC,
 "walls":[{"path":[r2(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[{"at":r2((x,y)),"type":typ,**({"unit":u} if u is not None else {})} for x,y,typ,u in L],
 "doors":[{"at":r2((x,y)),"width":w,"kind":k} for x,y,w,k in D]}
json.dump(out, open('layout.json','w'))
print("wrote layout.json")
