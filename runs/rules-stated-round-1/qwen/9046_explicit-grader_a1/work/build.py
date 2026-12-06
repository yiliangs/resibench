import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

d = json.load(open('/home/agent/work/input.json'))
ANG = 46.5
c, s = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
def irot(p):
    u, v = p
    return (round(u*c - v*s, 2), round(u*s + v*c, 2))

FAC = 0.3
walls = []   # (path_rot, thickness)
labels = []  # (at_rot, type, unit)
doors = []   # (at_rot, width, kind)

def W(path, t):
    walls.append((path, t))
def L(at, typ, unit=None):
    labels.append((at, typ, unit))
def D(at, w, kind):
    doors.append((at, w, kind))

# ---------------- UPPER CLUSTER ----------------
# demising / core walls
W([(25.21,7.45),(37.58,7.45)],0.2)     # unit1 north
W([(30.56,7.45),(30.56,13.8)],0.2)     # unit0 east
W([(30.56,11.87),(37.58,11.87)],0.2)   # landingA north / unit5 south / stair north
W([(25.21,13.8),(30.56,13.8)],0.2)     # unit0 north
W([(26.21,-1.5),(37.58,-1.5)],0.2)     # unit1 south / unit3 north (jog)

# unit 0  (1.5 rooms) u[25.21,30.56] v[7.45,13.8]
W([(25.21,9.85),(28.06,9.85)],0.0)     # kitchen open to living
W([(28.06,7.45),(28.06,9.85)],0.3)    # kitchen|bath
W([(28.06,9.85),(30.56,9.85)],0.3)    # bath north
L((27.8,11.8),'living',0); L((26.6,8.6),'kitchen',0); L((29.3,8.6),'bathroom',0)
D((30.56,11.0),0.95,'entrance'); D((29.3,9.85),0.8,'room')

# unit 1 (4.5) u[25.21,37.58] v[-1.5,7.45]
W([(30.56,-1.5),(30.56,7.45)],0.2)    # spine west
W([(32.16,-1.5),(32.16,7.45)],0.2)    # spine east
W([(25.21,3.45),(30.56,3.45)],0.2)    # bed1a|bed1b
W([(32.16,1.45),(37.58,1.45)],0.2)    # living|bed1c
W([(34.56,5.05),(34.56,7.45)],0.0)     # kitchen open east
W([(34.56,2.65),(34.56,5.05)],0.2)    # bath1 east
W([(32.16,5.05),(34.56,5.05)],0.2)    # bath1|kitchen  (overrides open? keep wall here)
W([(32.16,2.65),(34.56,2.65)],0.2)    # bath1 south
W([(28.16,-1.5),(28.16,0.9)],0.2)     # bath2 ensuite west
W([(28.16,0.9),(30.56,0.9)],0.2)      # bath2 ensuite north
L((27.8,5.45),'bedroom',1); L((26.5,2.0),'bedroom',1); L((34.8,0.0),'bedroom',1)
L((36.0,4.5),'living',1); L((33.36,6.25),'kitchen',1); L((33.36,3.85),'bathroom',1)
L((29.36,-0.3),'bathroom',1); L((31.36,3.0),'corridor',1)
D((31.36,7.45),0.95,'entrance')
D((30.56,5.45),0.8,'room'); D((30.56,2.0),0.8,'room')
D((32.16,2.0),0.8,'room'); D((32.16,3.85),0.8,'room'); D((32.16,0.0),0.8,'room')
D((29.36,0.9),0.8,'room')

# unit 5 (5.5) north region
W([(35.58,11.87),(35.58,13.8)],0.3)   # hallA|bath1
W([(32.16,13.8),(37.58,13.8)],0.3)    # hallA/bath1 north | living
W([(30.56,13.8),(30.56,23.1)],0.3)    # hall2 west
W([(32.16,13.8),(32.16,23.1)],0.3)    # hall2 east
W([(25.21,18.45),(30.56,18.45)],0.3)  # bed5a|bed5b
W([(32.16,18.6),(37.58,18.6)],0.3)    # living|kitchen/bed5c
W([(34.5,18.6),(34.5,23.1)],0.3)      # kitchen/bath2|bed5c
W([(32.16,21.0),(34.5,21.0)],0.3)     # kitchen|bath2
W([(28.69,23.1),(34.05,23.1)],0.2)     # cap south
L((33.0,12.8),'corridor',5); L((36.58,12.8),'bathroom',5)
L((27.8,16.1),'bedroom',5); L((27.8,20.8),'bedroom',5); L((35.0,16.2),'living',5)
L((33.3,19.8),'kitchen',5); L((33.3,22.0),'bathroom',5); L((36.0,20.8),'bedroom',5)
L((31.36,24.6),'bedroom',5)
D((31.5,11.87),0.95,'entrance')
D((35.58,12.8),0.8,'room')
D((30.56,16.1),0.8,'room'); D((30.56,20.8),0.8,'room')
D((32.16,16.2),0.8,'room'); D((32.16,19.8),0.8,'room'); D((32.16,22.0),0.8,'room')
D((36.0,18.6),0.8,'room'); D((31.36,23.1),0.8,'room')

# ---------------- LOWER CLUSTER ----------------
W([(26.21,-11.87),(38.59,-11.87)],0.2) # unit3 south
W([(31.56,-25.0),(31.56,-11.87)],0.2)  # unit2 east
W([(31.56,-16.35),(38.59,-16.35)],0.2) # landingB south / unit4 north / stair south
W([(26.21,-25.0),(31.56,-25.0)],0.2)   # unit2 south

# unit 3 (4.5) u[26.21,38.59] v[-11.87,-1.5]
W([(31.56,-11.87),(31.56,-1.5)],0.3)  # spine west
W([(33.16,-11.87),(33.16,-1.5)],0.3)  # spine east
W([(26.21,-6.7),(31.56,-6.7)],0.3)    # bed3a|bed3b
W([(33.16,-6.5),(38.59,-6.5)],0.3)    # living|bed3c
W([(35.56,-11.87),(35.56,-9.87)],0.0)  # kitchen open east
W([(35.56,-9.87),(35.56,-8.07)],0.3)  # bath1 east
W([(33.16,-9.87),(35.56,-9.87)],0.3)  # bath1|kitchen
W([(33.16,-8.07),(35.56,-8.07)],0.3)  # bath1 south
W([(29.16,-3.9),(29.16,-1.5)],0.3)    # bath2 ensuite west
W([(29.16,-3.9),(31.56,-3.9)],0.3)    # bath2 ensuite south
L((28.8,-9.3),'bedroom',3); L((27.5,-5.0),'bedroom',3); L((35.8,-4.0),'bedroom',3)
L((37.0,-9.0),'living',3); L((34.36,-10.87),'kitchen',3); L((34.36,-8.97),'bathroom',3)
L((30.36,-2.7),'bathroom',3); L((32.36,-6.0),'corridor',3)
D((32.36,-11.87),0.95,'entrance')
D((31.56,-9.3),0.8,'room'); D((31.56,-5.0),0.8,'room')
D((33.16,-7.1),0.8,'room'); D((33.16,-8.97),0.8,'room'); D((33.16,-4.0),0.8,'room')
D((30.36,-3.9),0.8,'room')

# unit 2 (2.5) u[26.21,31.56] v[-25.0,-11.87]
W([(29.06,-15.5),(29.06,-11.87)],0.2) # kitchen/bath|hall
W([(26.21,-13.5),(29.06,-13.5)],0.2)  # kitchen|bath
W([(26.21,-15.5),(31.56,-15.5)],0.2)  # hall|living
W([(26.21,-20.0),(31.56,-20.0)],0.2)  # living|bedroom
L((28.8,-17.7),'living',2); L((28.8,-22.5),'bedroom',2); L((27.6,-14.5),'kitchen',2)
L((27.6,-12.7),'bathroom',2); L((30.3,-13.7),'corridor',2)
D((31.56,-14.0),0.95,'entrance')
D((30.3,-15.5),0.8,'room'); D((30.3,-20.0),0.8,'room')
D((29.06,-14.5),0.8,'room'); D((29.06,-12.7),0.8,'room')

# unit 4 (3.5) south region
W([(31.56,-26.7),(31.56,-16.35)],0.2) # hall2 west
W([(33.16,-26.7),(33.16,-16.35)],0.2) # hall2 east
W([(28.91,-26.7),(28.91,-25.0)],0.2)  # store|bath4
W([(33.16,-21.5),(38.59,-21.5)],0.2)  # living|bed4a
W([(35.56,-18.75),(35.56,-16.35)],0.0) # kitchen open east
W([(33.16,-18.75),(35.56,-18.75)],0.0) # kitchen open south
W([(29.71,-26.7),(35.06,-26.7)],0.2)   # cap north
L((36.5,-19.5),'living',4); L((35.8,-24.0),'bedroom',4); L((34.36,-17.55),'kitchen',4)
L((30.2,-25.85),'bathroom',4); L((27.5,-25.85),'storeroom',4); L((32.36,-28.3),'bedroom',4)
L((32.36,-21.0),'corridor',4)
D((32.36,-16.35),0.95,'entrance')
D((33.16,-19.0),0.8,'room'); D((33.16,-24.0),0.8,'room'); D((32.36,-26.7),0.8,'room')
D((31.56,-25.85),0.8,'room'); D((28.91,-25.85),0.8,'room')

# public landings
L((31.56,9.66),'corridor')   # landing A
L((32.56,-14.11),'corridor')# landing B

# ---------------- extend exterior wall ends into facade ----------------
def ext_pt(p):
    u,v=p
    if abs(u-25.21)<0.02: u=23.9
    elif abs(u-26.21)<0.02: u=24.9
    if abs(u-37.58)<0.02 or abs(u-38.59)<0.02: u=39.3
    return (u,v)
walls=[([ext_pt(p) for p in path],t) for path,t in walls]
# cap walls & jog: extend horizontal ends slightly
walls=[(path,t) for path,t in walls]
def fixpath(path):
    return path
for i,(path,t) in enumerate(walls):
    if len(path)==2:
        (u1,v1),(u2,v2)=path
        if abs(v1-23.1)<0.01 and abs(v2-23.1)<0.01 and abs(u1-28.69)<0.01:
            walls[i]=([(28.3,23.1),(34.4,23.1)],t)
        if abs(v1+26.7)<0.01 and abs(v2+26.7)<0.01 and abs(u1-29.71)<0.01:
            walls[i]=([(29.3,-26.7),(35.4,-26.7)],t)

# ---------------- emit ----------------
out = {"facade": FAC,
       "walls": [{"path":[irot(p) for p in path], "thickness": t} for path,t in walls],
       "labels": [{"at": irot(at), "type": typ, **({"unit":u} if u is not None else {})} for at,typ,u in labels],
       "doors": [{"at": irot(at), "width": w, "kind": k} for at,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))

# ---------------- local area check (rotated frame) ----------------
def rot(p):
    x,y=p; return (x*c+y*s, -x*s+y*c)
outline = Polygon([rot(p) for p in d['outline']])
def corepoly(cp):
    if isinstance(cp,dict):
        return Polygon([rot(p) for p in cp['exterior']], [[rot(p) for p in h] for h in cp['holes']])
    return Polygon([rot(p) for p in cp])
cores = unary_union([corepoly(cc['polygon']) for cc in d['cores']])
facband = outline.difference(outline.buffer(-FAC))
wpolys = [LineString(path).buffer(t/2, cap_style=2, join_style=2) for path,t in walls if t>0]
zlines = [LineString(path).buffer(0.005, cap_style=2, join_style=2) for path,t in walls if t==0]
block = unary_union([facband, cores]+wpolys+zlines)
free = outline.difference(block)
comps = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
net = {i:0.0 for i in range(6)}
rooms=[]
for comp in comps:
    lab=None
    for at,typ,u in labels:
        if comp.contains(Point(at)):
            lab=(typ,u); break
    if lab is None:
        if comp.area>0.5: print('UNLABELED', round(comp.area,2), comp.centroid.coords[0])
        continue
    typ,u=lab
    rooms.append((typ,u,round(comp.area,2)))
    if u is not None and typ!='balcony':
        net[u]+=comp.area
print('--- rooms ---')
for r in sorted(rooms,key=lambda x:(str(x[1]),x[0])): print(r)
print('--- net per unit vs target ---')
from collections import Counter
for p in d['programme']:
    i=p['unit_index']; t=p['net_area']
    cnt=Counter(typ for typ,u,a in rooms if u==i)
    rc=cnt['bedroom']+cnt['living']+0.5*cnt['kitchen']
    print(f"unit {i}: net {net[i]:.1f} target {t} dev {100*(net[i]-t)/t:+.1f}%  rooms={rc} (want {p['rooms']}) baths={cnt['bathroom']} {dict(cnt)}")
unused = outline.area - sum(comp.area for comp in comps) - cores.area
print('outline',round(outline.area,1),'free sum',round(sum(c.area for c in comps),1))
# coverage estimate
covered = unary_union([cores, block]+[comp for comp in comps]).area
print('coverage %', round(100*covered/outline.area,2))
