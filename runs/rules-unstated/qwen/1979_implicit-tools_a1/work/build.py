import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
TH = 32.4
C, S = math.cos(math.radians(TH)), math.sin(math.radians(TH))
def to_world(p):
    x, y = p
    return (x*C - y*S, x*S + y*C)
def to_local(p):
    x, y = p
    c, s = math.cos(math.radians(-TH)), math.sin(math.radians(-TH))
    return (x*c - y*s, x*s + y*c)

outline_w = Polygon(data['outline'])
outline = Polygon([to_local(p) for p in data['outline']])
cores = [Polygon([to_local(p) for p in c['polygon']]) for c in data['cores']]
FAC = 0.3

# ---- layout in local coords ----
walls = []   # (path, thickness)
labels = []  # (point, type, unit)
doors = []   # (point, width, kind)
def W(path, t): walls.append((path, t))
def L(p, ty, u=None): labels.append((p, ty, u))
def D(p, w, k): doors.append((p, w, k))

XL,XR,YB,YT = 11.0,25.5,-9.5,19.5   # overshoot targets (outside outline)
def shaft_wall(b, t=0.12):
    x0,y0,x1,y1=b
    h=t/2
    W([(x0-h,y0-h),(x1+h,y0-h),(x1+h,y1+h),(x0-h,y1+h),(x0-h,y0-h)],t)

# stair local bounds u 17.844-22.781, v 3.795-6.547
SW=17.84; SS=3.80; SN=6.55; SE=22.78
CW=15.00            # corridor west wall
CN=8.10             # corridor north wall (shaft3 south face at v8.185)
W([(XL,5.0),(CW,5.0)],0.2)        # unit0 kitchen south (unit0|unit1)
W([(CW,SS),(SW,SS)],0.2)          # landing south v3.8
W([(17.744,3.695),(SE,3.695)],0.2)   # stair south (inner face = core 3.795)
W([(CW,SS),(CW,CN)],0.2)          # corridor west
W([(CW,CN),(SE,CN)],0.15)         # corridor north
W([(17.744,3.695),(17.744,6.647)],0.2)  # stair west (inner face = core 17.844)
W([(17.744,6.647),(SE,6.647)],0.2)      # stair north (inner face = core 6.547)
D((17.6,SS),1.0,'entrance')       # unit1 entrance from landing
D((16.7,CN),1.0,'entrance')       # unit0 entrance from north arm
D((17.744,5.2),0.9,'room')        # landing -> stair
L((16.4,7.0),'corridor')          # public corridor

# ---- UNIT 0 ----
W([(XL,CN),(CW,CN)],0.1)          # kitchen north wall
D((13.8,CN),0.85,'room')
L((13.7,6.0),'kitchen',0)
H=9.60
W([(XL,H),(XR,H)],0.15)           # hall strip north wall
L((18.5,8.95),'corridor',0)
V1=16.50
W([(V1,H),(V1,YT)],0.12)
W([(XL,11.9),(V1,11.9)],0.12)
W([(XL,15.2),(V1,15.2)],0.12)
L((14.8,10.7),'bathroom',0)
L((14.5,13.5),'bedroom',0)
L((14.5,16.9),'bedroom',0)
D((V1,10.7),0.8,'room')
D((V1,13.5),0.85,'room')
D((V1,16.6),0.85,'room')
H2=14.20
W([(V1,H2),(XR,H2)],0.0)          # open living/dining
W([(V1,12.02),(XR,12.02)],0.12)
W([(19.8,H),(19.8,12.02)],0.12)   # storeroom west
L((19.6,16.4),'living',0)
L((19.6,13.0),'dining',0)
L((17.9,10.7),'corridor',0)
L((21.4,10.7),'storeroom',0)
D((17.9,H),0.9,'room')
D((17.9,12.02),0.9,'room')
D((19.8,10.7),0.8,'room')
shaft_wall((12.41,16.99,13.56,18.62))
shaft_wall((12.39,9.75,13.55,11.60))
shaft_wall((22.21,16.68,22.80,18.62))
shaft_wall((21.65,10.03,22.79,11.90))
shaft_wall((20.02,8.185,22.78,8.295),0.1)   # shaft3

# ---- UNIT 1 ----  (spine corridor u17.5-18.7)
SPW=17.5; SPE=18.7
W([(SPW,YB),(SPW,SS)],0.12)       # spine west (also kitchen east)
W([(SPE,YB),(SPE,SS)],0.12)       # spine east (also dining west)
W([(XL,0.4),(SPW,0.4)],0.12)      # kitchen south
W([(SPE,0.52),(XR,0.52)],0.12)    # dining south (clear of shaft6 top 0.44)
D((SPW,2.2),0.85,'room'); L((15.0,2.2),'kitchen',1)
W([(SPE,1.5),(XR,1.5)],0.12)      # bath2 | dining (middle-east)
D((SPE,1.0),0.8,'room');  L((20.7,1.0),'bathroom',1)
D((SPE,2.6),0.9,'room');  L((20.7,2.6),'dining',1)
L((18.1,-1.0),'corridor',1)       # spine hall
# west column
W([(XL,-6.4),(SPW,-6.4)],0.12)
W([(XL,-2.9),(SPW,-2.9)],0.12)
L((15.7,-7.3),'bathroom',1); D((SPW,-7.3),0.8,'room')
L((15.5,-4.6),'bedroom',1); D((SPW,-4.6),0.85,'room')
L((15.9,-1.6),'bedroom',1); D((SPW,-1.6),0.85,'room')
# east column
W([(SPE,-2.9),(XR,-2.9)],0.12)    # living north
L((21.5,-5.6),'living',1); D((SPE,-5.5),0.9,'room')
L((21.5,-1.2),'bedroom',1); D((SPE,-1.2),0.85,'room')   # bed3 spans to east facade
shaft_wall((13.92,-8.29,15.07,-6.65))
shaft_wall((23.73,-8.30,24.31,-6.35))
shaft_wall((23.17,-1.55,24.32,0.44))

# ---- build & measure ----
def finalize(path):
    # clamp an endpoint to the outline if it lies outside or in the facade band
    pts=[tuple(p) for p in path]
    if pts[0]==pts[-1]: return pts
    ring=outline.exterior
    for idx in (0,-1):
        p=pts[idx]
        q=pts[1] if idx==0 else pts[-2]
        outside = not outline.covers(Point(p))
        inband = ring.distance(Point(p)) < FAC-1e-6
        if outside or inband:
            d=(p[0]-q[0], p[1]-q[1]); n=math.hypot(*d)
            if n==0: continue
            d=(d[0]/n,d[1]/n)
            far=(q[0]+d[0]*60, q[1]+d[1]*60)
            hit=LineString([q,far]).intersection(ring)
            if not hit.is_empty:
                hp = hit if hit.geom_type=='Point' else sorted(hit.geoms,key=lambda g:Point(p).distance(g))[0]
                pts[idx]=(hp.x-d[0]*0.05, hp.y-d[1]*0.05)
    return pts

walls[:] = [(finalize(p),t) for p,t in walls]

def wall_poly(path,t):
    if t==0: return LineString(path).buffer(0.001)
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

facade_band = outline.difference(outline.buffer(-FAC))
wall_union = unary_union([wall_poly(p,t) for p,t in walls])
core_union = unary_union(cores)
free = outline.difference(facade_band).difference(wall_union).difference(core_union)
if free.geom_type=='Polygon':
    rooms=[free]
else:
    rooms=[g for g in free.geoms if g.geom_type=='Polygon']
print('n rooms', len(rooms))
tot={0:0.0,1:0.0}
covered=0.0
labelled_rooms=set()
for pt,ty,u in labels:
    P=Point(pt)
    found=[r for r in rooms if r.contains(P)]
    if not found:
        print('LABEL NOT IN ROOM', pt, ty, u); continue
    r=max(found,key=lambda r:r.area)
    labelled_rooms.add(id(r))
    print(f'{ty:10s} u={u} area={r.area:6.2f} at {pt}')
    if u is not None: tot[u]+=r.area
    covered+=r.area
print('unit totals', {k:round(v,2) for k,v in tot.items()})
unlab=[r for r in rooms if id(r) not in labelled_rooms]
print('unlabelled rooms:', [(round(r.area,3), tuple(round(v,2) for v in r.centroid.coords[0])) for r in unlab])
unlab_area=sum(r.area for r in unlab)
print('coverage', round(1-unlab_area/outline.area,4))
# door checks: point must lie on a wall centreline
for pt,w,k in doors:
    P=Point(pt)
    on=[i for i,(p,t) in enumerate(walls) if LineString(p).distance(P)<0.02]
    if not on: print('DOOR NOT ON WALL', pt, k)

# ---- emit world-coordinate JSON ----
def r2(p):
    w=to_world(p)
    return [round(w[0],2), round(w[1],2)]
out={'facade':FAC,
     'walls':[{'path':[r2(p) for p in path],'thickness':t} for path,t in walls],
     'labels':[{'at':r2(pt),'type':ty,**({'unit':u} if u is not None else {})} for pt,ty,u in labels],
     'doors':[{'at':r2(pt),'width':w,'kind':k} for pt,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json:', len(out['walls']),'walls,',len(out['labels']),'labels,',len(out['doors']),'doors')
