import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
theta = math.atan2(14.35-5.18, 33.67-13.98)
C, S = math.cos(theta), math.sin(theta)
def g(p):  # local -> global
    return (p[0]*C - p[1]*S, p[0]*S + p[1]*C)
def l(p):  # global -> local
    c,s = math.cos(-theta), math.sin(-theta)
    return (p[0]*c - p[1]*s, p[0]*s + p[1]*c)

outline = Polygon(inp['outline'])
FAC = 0.30
inner = outline.buffer(-FAC, join_style=2)
cores = [Polygon(c['polygon']) for c in inp['cores']]

walls = []   # (path_local, thickness)
labels = []  # (point_local, type, unit_or_None)
doors = []   # (point_local, width, kind)

def W(path, t): walls.append((path, t))
def L(p, ty, u=None): labels.append((p, ty, u))
def D(p, w, k): doors.append((p, w, k))

# ---- demising walls around staircase (stair local u 15.04..17.62, v -0.77..7.78)
W([(14.965,-2.0),(14.965,9.0)], 0.15)          # unit0 / stair
W([(17.695,-2.0),(17.695,9.0)], 0.15)          # stair / unit1
W([(14.90,7.995),(17.76,7.995)], 0.43)           # fill stair top gap
W([(14.90,-0.99),(17.76,-0.99)], 0.44)           # fill stair bottom gap

# ================= WEST UNIT (unit 0) =================
# partition P1 at u=10.13 (stub t0.42 covers shaft4 u9.92..10.34 v6.97..7.46)
W([(10.13,-2.0),(10.13,6.90)], 0.15)
W([(10.13,6.90),(10.13,9.0)], 0.42)
# loggia west strip (full height)
W([(5.80,-2.0),(5.80,9.0)], 0.15)
# living / kitchen open split
W([(5.80,3.80),(10.13,3.80)], 0.0)
# east zone: bedroom top, hall mid, bath+storage bottom, public lobby at stair
W([(10.13,4.40),(14.965,4.40)], 0.12)            # bedroom / hall+lobby
W([(10.13,2.40),(14.965,2.40)], 0.12)            # hall / bath+storage ; lobby bottom
W([(13.60,2.40),(13.60,4.40)], 0.12)            # hall / public lobby
W([(12.40,-2.0),(12.40,2.40)], 0.12)            # storage / bath
W([(14.66,-2.0),(14.66,1.30)], 0.06)            # bath / shaft1 wrap
W([(14.835,-0.78),(14.835,1.07)], 0.11)          # fill shaft1->stairwall gap

L((4.6,1.0),'balcony',0)
L((7.9,1.0),'living',0)
L((7.9,5.0),'kitchen',0)
L((12.5,6.2),'bedroom',0)
L((11.8,3.4),'corridor',0)
L((14.2,3.4),'corridor',None)     # public lobby
L((11.3,0.6),'storeroom',0)
L((13.5,0.6),'bathroom',0)

D((14.965,3.4),0.9,'room')      # stair -> public lobby
D((13.60,3.4),1.0,'entrance')   # lobby -> unit0 hall
D((5.80,1.0),0.9,'room')        # living->loggia
D((10.13,2.8),0.9,'room')       # hall->living
D((12.5,4.40),0.8,'room')       # hall->bedroom
D((11.3,2.40),0.8,'room')       # hall->storage
D((13.5,2.40),0.8,'room')       # hall->bath

# ================= EAST UNIT (unit 1) =================
# hall spine v 3.6..4.8
W([(17.695,3.60),(33.0,3.60)], 0.12)
W([(17.695,4.80),(33.0,4.80)], 0.12)
W([(33.0,3.60),(33.0,4.80)], 0.0)   # open hall->living
# public pram/lobby room bottom-west, off stair
W([(19.60,-2.0),(19.60,3.60)], 0.12)
# bedrooms bottom row
for u in (22.60,25.60,28.60,33.0):
    W([(u,-2.0),(u,3.60)], 0.12)
# shaft5 wrap (u17.87..17.93 v-0.76..1.32): thicken stair wall stub
W([(17.775,-0.76),(17.775,1.32)], 0.31)
# wet cluster top: bath1 u20.3..23.05 v5.96..7.91 ; bath2 u23.12..25.5
W([(20.30,5.96),(20.30,9.0)], 0.12)
W([(20.28,5.82),(22.88,5.82)], 0.10)   # embed shaft6
W([(23.05,5.865),(23.63,5.865)], 0.19) # embed shaft8
W([(23.085,4.80),(23.085,9.0)], 0.07) # embed shaft2 + kitchen/bath2 split
W([(20.30,5.96),(23.085,5.96)], 0.12)
W([(25.50,4.80),(25.50,9.0)], 0.12)
# storeroom top u25.5..27.3
W([(27.30,4.80),(27.30,9.0)], 0.12)
# shaft3 wrap u31.96..32.45 v7.31..7.77
W([(32.205,7.28),(32.205,9.0)], 0.45)
# loggia east (deep)
W([(36.00,-2.0),(36.00,9.0)], 0.15)

L((18.6,1.2),'corridor',None)    # public pram room
L((21.0,1.2),'bedroom',1)
L((24.1,1.2),'bedroom',1)
L((27.1,1.2),'bedroom',1)
L((30.3,1.2),'bedroom',1)
L((24.0,4.2),'corridor',1)
L((18.9,6.3),'kitchen',1)
L((21.6,6.9),'bathroom',1)
L((24.3,6.9),'bathroom',1)
L((26.4,6.3),'storeroom',1)
L((33.5,2.0),'living',1)
L((37.0,3.5),'balcony',1)

D((17.695,4.2),1.0,'entrance')  # stair -> unit1 hall
D((17.695,2.0),0.9,'room')      # stair -> pram room
D((18.6,3.60),0.8,'room')       # pram -> hall
for u in (21.0,24.1,27.1,30.3):
    D((u,3.60),0.8,'room')
D((18.9,4.80),0.9,'room')   # hall->kitchen
D((20.30,6.9),0.8,'room')   # kitchen->bath1
D((24.3,4.80),0.8,'room')   # hall->bath2
D((26.4,4.80),0.7,'room')   # hall->storeroom
D((36.00,3.5),0.9,'room')   # living->loggia

# ---------------- build & measure ----------------
def clip(path):
    ln = LineString([g(p) for p in path]).intersection(outline)
    if ln.is_empty: return [g(p) for p in path]
    if ln.geom_type=='LineString': return list(ln.coords)
    if ln.geom_type=='MultiLineString':
        best=max(ln.geoms,key=lambda x:x.length); return list(best.coords)
    return [g(p) for p in path]

def build():
    wbuf = []
    zero = []
    for path,t in walls:
        gp = clip(path)
        if t>0:
            wbuf.append(LineString(gp).buffer(t/2, cap_style=2, join_style=2))
        else:
            zero.append(LineString(gp))
    region = inner.difference(unary_union(cores)).difference(unary_union(wbuf))
    lines = [region.boundary] + zero
    faces = list(polygonize(unary_union(lines)))
    faces = [f for f in faces if region.covers(f.representative_point())]
    return faces, region

faces, region = build()
print('num faces', len(faces))
tot=0; assigned=0
res=[]
for f in faces:
    lab=None
    for p,ty,u in labels:
        if f.covers(Point(g(p))):
            lab=(ty,u); break
    a=f.area
    tot+=a
    if lab: assigned+=a
    res.append((a,lab,f))
for a,lab,f in sorted(res,key=lambda r:-r[0]):
    print(f'{a:7.2f}  {lab}')
print('total face area', round(tot,2), 'assigned', round(assigned,2))
print('inner area', round(inner.area,2), 'cores', round(sum(c.area for c in cores),2))
# coverage: faces + walls + cores + facade
wallarea = unary_union([LineString([g(p) for p in path]).buffer(t/2,cap_style=2,join_style=2) for path,t in walls if t>0]).intersection(outline).area
cov = tot + wallarea + sum(c.area for c in cores) + (outline.area-inner.area)
print('coverage approx', round(cov,2), '/', round(outline.area,2), '=', round(cov/outline.area*100,2),'%')
# per unit net
for u in (0,1):
    s=sum(a for a,lab,f in res if lab and lab[1]==u and lab[0]!='balcony')
    print('unit',u,'net',round(s,2))

# ---------------- validation ----------------
print('\n--- VALIDATION ---')
# accurate coverage
facband = outline.difference(inner)
wunion = unary_union([LineString(clip(path)).buffer(t/2,cap_style=2,join_style=2) for path,t in walls if t>0])
labeled = unary_union([f for a,lab,f in res if lab])
covered = unary_union([labeled, wunion, unary_union(cores), facband]).intersection(outline)
print('coverage %', round(covered.area/outline.area*100,3))
unused = outline.difference(covered)
print('unused area', round(unused.area,3))
# label clearance
for p,ty,u in labels:
    gp=Point(g(p))
    inwall = wunion.covers(gp) or facband.covers(gp) or any(c.covers(gp) for c in cores)
    if inwall: print('LABEL IN WALL/CORE:', ty,u,p)
# room counts
from collections import Counter
for u in (0,1):
    c=Counter(lab[0] for a,lab,f in res if lab and lab[1]==u)
    print('unit',u,'rooms',dict(c))
# door checks: find wall, adjacent faces
def door_wall(pt):
    best=None
    for path,t in walls:
        ln=LineString(path)
        d=ln.distance(Point(pt))
        if d<0.02:
            # project to get direction
            pr=ln.project(Point(pt))
            a=ln.interpolate(max(0,pr-0.05)); b=ln.interpolate(min(ln.length,pr+0.05))
            dx,dy=b.x-a.x,b.y-a.y; L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
            best=(path,t,dx,dy,pr,ln.length); break
    return best
faceid={}
for i,(a,lab,f) in enumerate(res): faceid[i]=(lab,f)
def face_at_local(u,v):
    gp=Point(g((u,v)))
    for i,(a,lab,f) in enumerate(res):
        if f.covers(gp): return i
    return None
print('doors:')
for p,w,k in doors:
    dw=door_wall(p)
    if not dw: print('  DOOR NOT ON WALL', p,k); continue
    path,t,dx,dy,pr,lnlen=dw
    half=w/2
    ok_fit = pr-half>=-0.01 and pr+half<=lnlen+0.01
    # adjacent faces perpendicular
    nx,ny=-dy,dx
    off=t/2+0.06
    s1=face_at_local(p[0]+nx*off,p[1]+ny*off)
    s2=face_at_local(p[0]-nx*off,p[1]-ny*off)
    l1=res[s1][1] if s1 is not None else None
    l2=res[s2][1] if s2 is not None else None
    print(f'  {k:8s} w={w} fit={ok_fit} at {p} -> {l1} | {l2}')

# ---------------- export ----------------
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for path,t in walls:
    gp=clip(path)
    out['walls'].append({'path':[[round(x,2),round(y,2)] for x,y in gp],'thickness':t})
for p,ty,u in labels:
    gx,gy=g(p); d={'at':[round(gx,2),round(gy,2)],'type':ty}
    if u is not None: d['unit']=u
    out['labels'].append(d)
for p,w,k in doors:
    gx,gy=g(p); out['doors'].append({'at':[round(gx,2),round(gy,2)],'width':w,'kind':k})
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print('\nwrote layout.json:', len(out['walls']),'walls',len(out['labels']),'labels',len(out['doors']),'doors')
