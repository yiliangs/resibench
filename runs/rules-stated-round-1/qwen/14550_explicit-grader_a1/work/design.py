import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, linemerge
from shapely import affinity
import geom
from geom import OUT_L, CORES_L, to_world, THETA

FACADE = 0.22
STAIR = CORES_L[0]
ELEV = CORES_L[1]

def R(x0,y0,x1,y1):
    return box(x0,y0,x1,y1)

OUT_CLEAN = Polygon([(0.85,0.14),(25.21,0.14),(25.21,19.19),(19.31,19.19),
                     (19.31,21.04),(7.0,21.04),(7.0,19.20),(0.85,19.20)])
def clip(p):
    return p.intersection(OUT_L)

# ---- corridor ----
CS = Polygon([(8.9,7.6),(18.2,7.6),(18.2,6.8),(25.39,6.8),(25.39,9.11),(8.9,9.11)])
CW = R(7.4,7.6,10.415,13.9)
CORR = unary_union([CS,CW]).difference(STAIR).difference(ELEV)
CORR = clip(CORR)

# ---- unit shells ----
U0 = clip(R(17.5,0.13,25.39,7.6).difference(R(18.2,6.8,25.39,7.6)))
U4 = clip(R(10.2,0.13,17.5,7.6))
U1 = clip(unary_union([R(0.83,0.13,10.2,7.6), R(0.83,7.6,6.8,11.4)]))
U2 = clip(unary_union([R(0.83,11.4,7.4,19.22), R(7.4,13.9,12.0,21.06)]))
U3 = clip(R(12.0,9.11,25.39,21.06))

# ---- rooms: (name, unit, type, polygon) ----
rooms = []
def add(name,unit,typ,p):
    rooms.append((name,unit,typ,p))

# UNIT 0
add('u0_liv',0,'living', R(17.5,0.13,21.4,4.3))
add('u0_bed',0,'bedroom', R(21.4,0.13,25.39,4.3))
add('u0_kit',0,'kitchen', R(21.4,4.3,25.39,7.6))
add('u0_bath',0,'bathroom', R(17.5,4.3,19.5,7.6))
add('u0_hall',0,'corridor', R(19.5,4.3,21.4,7.6))
# UNIT 4
add('u4_liv',4,'living', R(10.2,0.13,13.9,4.3))
add('u4_bed',4,'bedroom', R(13.9,0.13,17.5,4.3))
add('u4_kit',4,'kitchen', R(13.9,4.3,17.5,7.6))
add('u4_bath',4,'bathroom', R(10.2,4.3,12.2,7.6))
add('u4_hall',4,'corridor', R(12.2,4.3,13.9,7.6))
# UNIT 1
add('u1_bed1',1,'bedroom', R(0.83,0.13,3.9,4.3))
add('u1_liv',1,'living', R(3.9,0.13,7.8,4.3))
add('u1_kit',1,'kitchen', R(7.8,0.13,10.2,4.3))
add('u1_bath1',1,'bathroom', R(7.8,4.3,10.2,6.2))
add('u1_hallA',1,'corridor', R(0.83,4.3,7.8,7.6))
add('u1_hallB',1,'corridor', R(7.8,6.2,10.2,7.6))
add('u1_bed2',1,'bedroom', R(0.83,7.6,4.2,11.4))
add('u1_bath2',1,'bathroom', R(4.2,7.6,6.8,11.4))
# UNIT 2
add('u2_bed1',2,'bedroom', R(0.83,11.4,4.0,15.4))
add('u2_bed2',2,'bedroom', R(0.83,15.4,4.0,19.22))
add('u2_bath',2,'bathroom', R(4.0,11.4,7.4,12.9))
add('u2_hall',2,'corridor', R(4.0,12.9,7.4,15.4))
add('u2_liv',2,'living', unary_union([R(4.0,15.4,7.4,19.22), R(7.4,16.5,12.0,21.06)]))
add('u2_kit',2,'kitchen', R(7.4,13.9,12.0,16.5))
# UNIT 3
add('u3_liv',3,'living', R(21.0,9.11,25.39,12.0))
add('u3_bed1',3,'bedroom', R(21.0,12.0,25.39,15.7))
add('u3_bed2',3,'bedroom', R(21.0,15.7,25.39,19.22))
add('u3_hall',3,'corridor', unary_union([R(18.8,9.11,21.0,19.22), R(18.8,19.22,19.31,21.06)]))
add('u3_pocket',3,'corridor', R(12.96,12.45,18.8,13.66))
add('u3_kit',3,'kitchen', R(14.5,13.66,17.8,16.5))
add('u3_bath1',3,'bathroom', R(12.0,13.66,14.5,16.5))
add('u3_bed3',3,'bedroom', R(12.0,16.5,15.0,21.06))
add('u3_bath2',3,'bathroom', R(15.0,16.5,17.8,19.22))
add('u3_hallN',3,'corridor', R(15.0,19.22,18.8,21.06))

# clip rooms to their unit shell and remove cores
shells = {0:U0,1:U1,2:U2,3:U3,4:U4}
clean = []
for name,unit,typ,p in rooms:
    p = p.intersection(shells[unit]).intersection(OUT_CLEAN).difference(STAIR).difference(ELEV)
    clean.append((name,unit,typ,p))
rooms = clean

# open connections (same unit, thickness 0)
OPEN = {
 frozenset(['u0_liv','u0_hall']),
 frozenset(['u4_liv','u4_hall']),
 frozenset(['u1_liv','u1_kit']),
 frozenset(['u1_hallA','u1_hallB']),
 frozenset(['u2_liv','u2_kit']),
 frozenset(['u3_hall','u3_pocket']),
 frozenset(['u3_hall','u3_hallN']),
 frozenset(['u3_kit','u3_pocket']),
}

# ---- build arrangement ----
def edges_of(poly):
    segs=[]
    def ring(coords):
        cs=list(coords)
        for a,b in zip(cs[:-1],cs[1:]):
            segs.append(LineString([a,b]))
    if poly.geom_type=='Polygon':
        ring(poly.exterior.coords)
        for h in poly.interiors: ring(h.coords)
    elif poly.geom_type=='MultiPolygon':
        for g in poly.geoms:
            ring(g.exterior.coords)
            for h in g.interiors: ring(h.coords)
    return segs

lines = edges_of(OUT_L)
for c in CORES_L: lines += edges_of(c)
lines += edges_of(CORR)
for name,unit,typ,p in rooms: lines += edges_of(p)
ml = unary_union(lines)
faces = list(polygonize(ml))

# assign each face a label
def label_of(pt):
    for name,unit,typ,p in rooms:
        if p.covers(pt): return (name,unit,typ)
    if CORR.covers(pt): return ('corridor',None,'corridor')
    for i,c in enumerate(CORES_L):
        if c.covers(pt): return ('core%d'%i,None,'core')
    return (None,None,None)

faceinfo=[]
for f in faces:
    rep=f.representative_point()
    lab=label_of(rep)
    faceinfo.append((f,lab))

# thickness between two labels
def thick(la,lb):
    na,ua,ta=la; nb,ub,tb=lb
    if ta=='core' or tb=='core':
        # core vs unit -> wall; core vs corridor -> open
        if ta=='core' and tb=='corridor' and ub is None: return 0.0
        if tb=='core' and ta=='corridor' and ua is None: return 0.0
        if ua is None and ub is None: return 0.0
        return 0.15
    if ua is None and ub is None: return 0.0  # corridor-corridor
    if ua is None or ub is None: return 0.15  # unit vs public corridor
    if ua!=ub: return 0.15
    if frozenset([na,nb]) in OPEN: return 0.0
    if ta=='corridor' and tb=='corridor': return 0.0
    return 0.10

# collect wall segments (internal edges), skip exterior (face vs None outside)
from collections import defaultdict
wall_segs=[]
# build edge -> adjacent faces
edge_faces=defaultdict(list)
for f,lab in faceinfo:
    for e in edges_of(f):
        key=tuple(sorted([tuple(round(c,6) for c in e.coords[0]),tuple(round(c,6) for c in e.coords[1])]))
        edge_faces[key].append((e,lab))

for key,lst in edge_faces.items():
    if len(lst)<2:
        continue  # boundary edge (exterior) -> facade
    labs=[l for _,l in lst]
    # skip if both outside
    if all(l[0] is None for l in labs): continue
    t=thick(labs[0],labs[1])
    e=lst[0][0]
    wall_segs.append((e,t))

# merge collinear segments by thickness
def merge_segs(segs):
    byt=defaultdict(list)
    for e,t in segs: byt[t].append(e)
    out=[]
    for t,es in byt.items():
        m=linemerge(unary_union(es))
        if m.geom_type=='LineString': out.append((m,t))
        else:
            for g in m.geoms: out.append((g,t))
    return out

merged=merge_segs(wall_segs)

# ---- area estimate ----
def net_area(unit):
    a=0
    for f,lab in faceinfo:
        if lab[1]==unit and lab[2]!='balcony':
            a+=f.area
    return a
# subtract wall halves & facade approx by buffering
wallbuf=unary_union([e.buffer(t/2) for e,t in merged if t>0])
facade_band=OUT_L.difference(OUT_L.buffer(-FACADE))
print('=== gross face areas per unit (before wall/facade deduction) ===')
for u in range(5):
    print('unit',u,'gross %.2f'%net_area(u))
print('corridor gross %.2f'%sum(f.area for f,l in faceinfo if l[1] is None and l[2]=='corridor'))
print('plate %.2f'%OUT_L.area)
# net approx: face area minus (wallbuf within face)/... approximate
print('=== approx net (face minus half-wall minus facade) ===')
for u in range(5):
    tot=0
    for f,lab in faceinfo:
        if lab[1]==u:
            deduct=f.intersection(wallbuf).area + f.intersection(facade_band).area
            tot+=f.area-deduct
    print('unit',u,'net~%.2f'%tot)

# ---- emit JSON ----
def rnd(p):
    if hasattr(p,'x'): p=(p.x,p.y)
    w=to_world(p)
    return [round(w[0],2),round(w[1],2)]

def clean_path(coords):
    path=[]
    for c in coords:
        p=rnd(c)
        if not path or path[-1]!=p:
            path.append(p)
    if len(path)>=2 and path[0]==path[-1] and len(path)>2:
        pass
    return path

walls=[]
for e,t in merged:
    path=clean_path(e.coords)
    if len(path)<2: continue
    walls.append({'path':path,'thickness':round(t,2)})

labels=[]
for name,unit,typ,p in rooms:
    rep=p.representative_point()
    labels.append({'at':rnd(rep),'type':typ,'unit':unit})
# public corridor label
rep=CORR.representative_point()
labels.append({'at':rnd(rep),'type':'corridor'})

# ---- doors (local coords) ----
DOORS = [
 # entrances
 (20.4,6.8,1.0,'entrance'),(13.0,7.6,1.0,'entrance'),(8.5,7.6,1.0,'entrance'),
 (7.4,13.4,0.95,'entrance'),(19.5,9.11,1.0,'entrance'),
 # unit0
 (21.4,2.5,0.8,'room'),(21.4,6.0,0.8,'room'),(19.5,5.5,0.8,'room'),
 # unit4
 (13.9,2.5,0.8,'room'),(13.9,6.6,0.8,'room'),(12.2,5.5,0.8,'room'),
 # unit1
 (2.0,4.3,0.8,'room'),(5.5,4.3,0.8,'room'),(2.0,7.6,0.8,'room'),
 (5.5,7.6,0.8,'room'),(7.8,5.0,0.8,'room'),
 # unit2
 (4.0,13.5,0.8,'room'),(5.5,12.9,0.8,'room'),(4.0,17.0,0.8,'room'),
 (5.5,15.4,0.8,'room'),(7.4,14.5,0.8,'room'),
 # unit3
 (21.0,10.5,0.8,'room'),(21.0,13.8,0.8,'room'),(21.0,17.4,0.8,'room'),
 (13.2,13.66,0.8,'room'),(15.0,20.0,0.8,'room'),(16.4,19.22,0.8,'room'),
]
doors=[{'at':rnd((x,y)),'width':w,'kind':k} for x,y,w,k in DOORS]
out={'facade':FACADE,'walls':walls,'labels':labels,'doors':doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('walls',len(walls),'labels',len(labels))
# save room rects for door placement reference
import pickle
pickle.dump({'rooms':rooms,'CORR':CORR,'shells':shells,'merged':merged,'faceinfo':faceinfo},open('/home/agent/work/design.pkl','wb'))
