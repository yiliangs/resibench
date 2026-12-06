import json, math
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

data = json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
OUT = Polygon(data['outline'])
TH = math.radians(35.0)
C, S = math.cos(TH), math.sin(TH)
def xy(u, v):
    return (u*C - v*S, u*S + v*C)
def uv(x, y):
    return (x*C + y*S, -x*S + y*C)

FAC = 0.3
# cores in xy
cores = []
for core in data['cores']:
    p = core['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    cores.append((core['type'], poly))
CORE_U = unary_union([p for _, p in cores])

# ---- wall definitions in (u,v) ----
# each: (points, thickness, clip_ends)  clip_ends: set of indices to extend to facade
W = []
def wall(pts, t, clip=()):
    W.append((pts, t, set(clip)))

# Unit0 south boundary / stair north wall / demising to unit2
wall([(11.0,6.25),(18.66,6.25)], 0.36, {0})          # to unit2, west end to facade
wall([(18.66,6.25),(18.66,6.15)], 0.36)             # jog
wall([(18.66,6.15),(23.35,6.15)], 0.16)             # stair north wall
wall([(23.35,6.15),(23.35,6.40)], 0.20)             # jog
wall([(23.35,6.40),(25.4,6.40)], 0.20, {1})         # east of stair, east end to facade

# Unit2 east wall / stair west wall
wall([(18.56,-8.4),(18.56,6.07)], 0.20, {0})        # south end to facade

# Unit0 internal
wall([(11.5,10.4),(17.6,10.4)], 0.12, {0})          # south row / hall main (west part)
wall([(20.0,10.4),(25.0,10.4)], 0.12, {1})          # east part (gap 17.6-20 = hall open)
wall([(11.5,11.6),(25.0,11.6)], 0.12, {0,1})        # hall main / north row
wall([(14.4,6.25),(14.4,10.4)], 0.12)               # bedA/kitchen
wall([(17.6,6.25),(17.6,10.4)], 0.12)               # kitchen/hall stub
wall([(20.0,6.15),(20.0,10.4)], 0.12)               # hall stub/bath1
wall([(22.4,6.15),(22.4,10.4)], 0.12)               # bath1/bath2+storage
wall([(22.4,8.8),(25.0,8.8)], 0.12, {1})            # bath2/storage
wall([(17.0,11.6),(17.0,16.1)], 0.12, {1})          # living/bedB
wall([(19.7,11.6),(19.7,16.1)], 0.12, {1})          # bedB/bedC
wall([(22.4,11.6),(22.4,16.1)], 0.12, {1})          # bedC/bedD

# Unit2 internal
wall([(15.0,-3.5),(15.0,6.25)], 0.12)               # west col / east col
wall([(11.5,-3.5),(18.56,-3.5)], 0.12, {0})         # living / bed2+hall
wall([(11.5,0.0),(15.0,0.0)], 0.12, {0})            # bed2/bath
wall([(11.5,2.5),(15.0,2.5)], 0.12, {0})            # bath/bed1
wall([(15.0,2.5),(18.56,2.5)], 0.0)                 # hall/dining OPEN
wall([(16.7,-1.5),(18.56,-1.5)], 0.12)              # storage north
wall([(16.7,-3.5),(16.7,-1.5)], 0.12)               # storage west
wall([(15.0,-8.0),(15.0,-5.3),(18.56,-5.3)], 0.0, {0})  # kitchen OPEN to living (L)

# Corridor walls
wall([(18.56,-2.45),(23.36,-2.45)], 0.20)           # corridor / balcony(unit2) north
wall([(23.36,-8.4),(23.36,-2.45)], 0.20, {0})       # balcony(unit2) east / corridor west
wall([(25.3,-8.4),(25.3,-0.3)], 0.20, {0})          # corridor east / unit1 west
# Unit1 internal
wall([(23.43,-0.45),(23.43,4.0)], 0.16)             # living west / stair east
wall([(23.43,-0.3),(35.5,-0.3)], 0.12, {1})         # living/kitchen/storage south (continuous)
wall([(28.5,2.3),(35.8,2.3)], 0.20, {1})            # balcony(unit1) south
wall([(28.5,2.3),(28.5,4.0)], 0.20)                 # living arm / balcony west
wall([(30.5,-0.3),(30.5,2.3)], 0.0)                 # living/kitchen OPEN
wall([(34.0,-0.3),(34.0,2.3)], 0.12)                # kitchen/storage
wall([(25.3,-3.5),(32.8,-3.5)], 0.12)               # bed1+bed2 / hall
wall([(28.7,-7.9),(28.7,-3.5)], 0.12, {0})          # bed1/bed2
wall([(32.5,-7.9),(32.5,-0.3)], 0.12, {0})          # bed2/bed3
wall([(28.0,-2.3),(32.5,-2.3)], 0.12)               # hall strip / bath1+bath2
wall([(28.0,-2.3),(28.0,-0.3)], 0.12)               # hall main / bath1 (strip open to main)
wall([(30.4,-2.3),(30.4,-0.3)], 0.12)               # bath1/bath2

# shaft rings (demising core to room)
wall([(11.48,1.68),(11.75,1.68),(11.75,2.30),(11.48,2.30),(11.48,1.68)], 0.10)
wall([(28.56,-2.13),(28.98,-2.13),(28.98,-1.96),(28.56,-1.96),(28.56,-2.13)], 0.10)

# ---- clip exterior endpoints to facade band ----
def clip_point(prev, end):
    # find outline boundary crossing nearest to intended end, pull back 0.12 toward prev
    d = (end[0]-prev[0], end[1]-prev[1])
    L = math.hypot(*d)
    if L == 0: return end
    d = (d[0]/L, d[1]/L)
    a = (prev[0]-d[0]*60, prev[1]-d[1]*60)
    b = (end[0]+d[0]*60, end[1]+d[1]*60)
    line = LineString([a, b])
    inter = line.intersection(OUT.exterior)
    pts = []
    if inter.is_empty: return end
    geoms = inter.geoms if hasattr(inter,'geoms') else [inter]
    for g in geoms:
        if g.geom_type=='Point': pts.append((g.x,g.y))
        elif g.geom_type=='MultiPoint': pts += [(p.x,p.y) for p in g.geoms]
    best=None; bd=1e9
    for p in pts:
        dist=math.hypot(p[0]-end[0],p[1]-end[1])
        if dist<bd: bd=dist; best=p
    if best is None: return end
    return (best[0]-d[0]*0.12, best[1]-d[1]*0.12)

walls_out=[]
for pts,t,clip in W:
    p = [xy(u,v) for u,v in pts]
    if 0 in clip:
        p[0] = clip_point(p[1], p[0])
    if (len(p)-1) in clip:
        p[-1] = clip_point(p[-2], p[-1])
    xyp = [(round(x,2),round(y,2)) for x,y in p]
    walls_out.append({"path":xyp,"thickness":t})

# ---- labels & doors in uv ----
labels_uv = [
 (13.0,8.3,'bedroom',0),     # bedA
 (16.0,8.3,'kitchen',0),
 (21.2,8.3,'bathroom',0),    # bath1
 (23.7,7.5,'bathroom',0),    # bath2
 (23.7,9.6,'storeroom',0),
 (18.0,11.0,'corridor',0),   # hall main
 (14.0,13.8,'living',0),
 (18.3,13.8,'bedroom',0),    # bedB
 (21.0,13.8,'bedroom',0),    # bedC
 (23.7,13.8,'bedroom',0),    # bedD
 (13.0,-6.0,'living',2),
 (16.7,-6.5,'kitchen',2),
 (13.2,-1.7,'bedroom',2),    # bed2
 (13.2,1.2,'bathroom',2),
 (13.2,4.3,'bedroom',2),     # bed1
 (16.0,0.5,'corridor',2),    # hall
 (17.6,-2.5,'storeroom',2),
 (16.7,4.3,'dining',2),
 (21.0,-5.0,'balcony',2),
 (24.3,-1.5,'corridor',None),# public corridor
 (26.5,1.0,'living',1),
 (32.0,0.8,'kitchen',1),
 (27.0,-5.5,'bedroom',1),    # bed1
 (30.7,-5.5,'bedroom',1),    # bed2
 (34.0,-5.5,'bedroom',1),    # bed3
 (26.5,-1.8,'corridor',1),   # hall
 (29.2,-1.2,'bathroom',1),   # bath1
 (31.6,-1.2,'bathroom',1),   # bath2
 (34.7,1.0,'storeroom',1),
 (32.0,3.3,'balcony',1),
]
doors_uv = [
 (19.2,6.15,0.95,'entrance'),
 (15.0,11.6,0.8,'room'),
 (16.0,10.4,0.8,'room'),
 (13.0,10.4,0.8,'room'),
 (18.3,11.6,0.8,'room'),
 (21.0,11.6,0.8,'room'),
 (23.7,11.6,0.8,'room'),
 (20.0,8.0,0.8,'room'),
 (22.4,7.6,0.8,'room'),
 (23.7,10.4,0.8,'room'),
 (18.56,1.0,0.95,'entrance'),
 (16.0,-3.5,0.8,'room'),
 (15.0,-1.7,0.8,'room'),
 (15.0,1.2,0.8,'room'),
 (15.0,4.3,0.8,'room'),
 (17.6,-1.5,0.8,'room'),
 (18.56,-5.0,0.8,'room'),
 (25.3,-1.5,0.95,'entrance'),
 (26.5,-0.3,0.8,'room'),
 (27.0,-3.5,0.8,'room'),
 (30.7,-3.5,0.8,'room'),
 (32.5,-2.9,0.8,'room'),
 (29.2,-2.3,0.8,'room'),
 (31.6,-2.3,0.8,'room'),
 (34.7,-0.3,0.8,'room'),
 (28.5,3.2,0.8,'room'),
]
labels=[]
for u,v,t,un in labels_uv:
    x,y=xy(u,v); d={"at":[round(x,2),round(y,2)],"type":t}
    if un is not None: d["unit"]=un
    labels.append(d)
doors=[]
for u,v,w,k in doors_uv:
    x,y=xy(u,v); doors.append({"at":[round(x,2),round(y,2)],"width":w,"kind":k})

layout={"facade":FAC,"walls":walls_out,"labels":labels,"doors":doors}
json.dump(layout, open('layout.json','w'))
print('wrote layout.json with', len(walls_out),'walls',len(labels),'labels',len(doors),'doors')
