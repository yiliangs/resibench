import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = data['outline']
cored = data['cores'][0]['polygon']
prog = {p['unit_index']: p for p in data['programme']}

O = np.array([6.99, 0.0])
u = np.array([0.77347227, 0.63383015])
n = np.array([-0.63383015, 0.77347227])
def to_xy(p):
    v = O + p[0]*u + p[1]*n
    return [round(float(v[0]),2), round(float(v[1]),2)]

FAC = 0.3
# ---- layout in (s,t) ----
# key lines
sA = 5.70      # unit0 | unit1
sB = 13.04     # unit1 | unit2 (core right edge)
tS = 5.30      # unit1 north/south split (core protrusion bottom)
tC = 9.45      # corridor south face (clear width ~1.21 m)
tTop = 10.72   # corridor north / facade inner
# core edges
cL = 10.46; cR = 13.04; cB = 6.34; cT = 10.72
pL = 10.17; pR = 11.84; pB = 5.30; pT = 6.36

walls = []   # (path_st, thickness)
def W(path, t): walls.append((path, t))

# Demising unit0/unit1 (to facade band bottom t=0.0 and top)
W([(sA,0.0),(sA,tTop)], 0.12)
# unit0 / balcony B1 base (strip+bump excluded from net)
W([(3.775,tTop),(6.85,tTop)], 0.12)
# unit1/unit2 boundary with nook jog
W([(sB,0.0),(sB,tS),(pR,tS),(pR,cB),(sB,cB),(sB,cT)], 0.12)
# corridor south wall (corridor / unit1 north)
W([(sA,tC),(cL,tC)], 0.12)
# corridor east wall (corridor / core)
W([(cL,tC),(cL,cT)], 0.12)
# unit1 / core walls
W([(cL,cB),(cL,tC)], 0.12)          # main left edge
W([(pL,pB),(pL,cB)], 0.12)          # protrusion west edge
W([(pL,pB),(pR,pB)], 0.12)          # protrusion bottom (unit1 south / core)
# balcony B2 separation (lower bump s 4.258..8.109 at t~0.03) split at sA
W([(4.258,0.03),(8.109,0.03)], 0.12)
W([(sA,0.03),(sA,-1.164)], 0.12)    # split B2 between unit0/unit1
# balcony B3 separation (upper right s 16.727..19.782 at t~11.01)
W([(16.727,11.01),(19.782,11.01)], 0.12)

# ---- UNIT 0 internal (s 0.3..5.7, t 0.3..10.72) ----
# west column living/bedroom split at s=3.3
W([(3.3,0.0),(3.3,11.02)], 0.10)
W([(0.0,4.5),(3.3,4.5)], 0.10)      # bedroom(south)/living(north)
# east column splits
W([(3.3,8.23),(sA,8.23)], 0.0)      # hall / kitchen open
W([(3.3,5.73),(sA,5.73)], 0.10)     # kitchen / bath
W([(3.3,3.23),(sA,3.23)], 0.10)     # bath / storeroom
# ---- UNIT 1 internal ----
# north/south block separation (kitchen/hall/notch above, bedroom/living below)
W([(sA,tS),(pL,tS)], 0.10)
# north block: hall s7.6..9.2 ; kitchen west ; bath east
W([(7.6,tS),(7.6,tC)], 0.0)         # kitchen / hall open
W([(9.2,cB),(9.2,tC)], 0.10)        # hall / bath
W([(9.2,cB),(pL,cB)], 0.10)         # bath bottom / hall notch
# south block bedroom/living split s=8.4
W([(8.4,0.0),(8.4,tS)], 0.10)
# ---- UNIT 2 internal (s 13.04..20.02) ----
W([(16.0,0.0),(16.0,11.01)], 0.10)  # west column / east(living+bed2)
W([(13.04,4.5),(16.0,4.5)], 0.10)   # bed1 / hall
W([(13.04,cB),(16.0,cB)], 0.10)     # hall / bath
W([(13.04,7.73),(16.0,7.73)], 0.10) # bath / kitchen
W([(16.0,4.5),(20.32,4.5)], 0.10)   # bed2 / living

labels = []  # (at_st, type, unit)
def L(at, ty, un=None): labels.append((at, ty, un))
# unit0
L((1.8,7.6),'living',0)
L((1.8,2.4),'bedroom',0)
L((4.5,9.5),'corridor',0)     # hall
L((4.5,7.0),'kitchen',0)
L((4.5,4.5),'bathroom',0)
L((4.5,1.7),'storeroom',0)
L((5.3,11.6),'balcony',0)     # B1
L((4.9,-0.6),'balcony',0)     # B2 west
# unit1
L((9.0,2.7),'living',1)
L((7.0,2.7),'bedroom',1)
L((8.4,7.4),'corridor',1)     # hall
L((6.6,7.4),'kitchen',1)
L((9.8,8.0),'bathroom',1)
L((6.9,-0.6),'balcony',1)     # B2 east
# unit2
L((18.0,7.6),'living',2)
L((14.5,2.4),'bedroom',2)
L((18.0,2.4),'bedroom',2)
L((14.5,9.2),'kitchen',2)
L((14.5,6.8),'bathroom',2)
L((14.5,5.2),'corridor',2)    # hall
L((18.2,11.6),'balcony',2)    # B3
# public corridor
L((8.0,10.1),'corridor',None)

doors = []  # (at_st, width, kind)
def D(at, w, k): doors.append((at, w, k))
# entrances
D((sA,9.9),0.95,'entrance')     # unit0 hall <- corridor
D((8.4,tC),0.95,'entrance')     # unit1 hall <- corridor
D((pR,5.8),0.95,'entrance')     # unit2 hall(nook) <- stair landing
D((cL,10.1),0.9,'room')         # corridor <- stair
# unit0 room doors
D((3.3,9.5),0.8,'room')         # hall-living
D((3.3,5.1),0.8,'room')         # living-bath
D((1.8,4.5),0.8,'room')         # living-bedroom
D((3.3,1.8),0.8,'room')         # bedroom-storeroom
D((4.5,tTop),0.9,'room')        # hall-balcony B1
D((4.9,0.03),0.9,'room')        # bedroom-balcony B2w
# unit1 room doors
D((8.0,tS),0.8,'room')          # hall-bedroom
D((8.8,tS),0.8,'room')          # hall-living
D((9.2,8.0),0.7,'room')         # hall-bath
D((6.9,0.03),0.9,'room')        # bedroom-balcony B2e
# unit2 room doors
D((16.0,5.2),0.8,'room')        # hall-living
D((14.5,cB),0.7,'room')         # hall-bath
D((16.0,9.0),0.8,'room')        # living-kitchen
D((14.5,4.5),0.8,'room')        # hall-bed1
D((18.0,4.5),0.8,'room')        # living-bed2
D((18.2,11.01),0.9,'room')      # living-balcony B3

# ---- transform & build model ----
walls_xy = [{"path":[to_xy(p) for p in path], "thickness":t} for path,t in walls]
labels_xy = [{"at":to_xy(a), "type":ty, **({"unit":un} if un is not None else {})} for a,ty,un in labels]
doors_xy = [{"at":to_xy(a), "width":w, "kind":k} for a,w,k in doors]

poly = Polygon(outline)
core = Polygon(cored['exterior'], cored['holes'])
core_solid = Polygon(cored['exterior'])
interior = poly.buffer(-FAC, join_style=2, mitre_limit=10)
bands = []
for w in walls_xy:
    if w['thickness']>0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
    else:
        bands.append(LineString(w['path']).buffer(0.004, cap_style=2, join_style=2))
wallu = unary_union(bands)
usable = interior.difference(core_solid).difference(wallu)
rooms = [g for g in (usable.geoms if hasattr(usable,'geoms') else [usable]) if g.area>0.05]

def room_at(pt):
    p = Point(pt)
    for i,r in enumerate(rooms):
        if r.contains(p): return i
    return None

# assign labels
assign = {}
for lab in labels_xy:
    i = room_at(lab['at'])
    if i is None:
        print("LABEL NOT IN ANY ROOM:", lab)
    else:
        assign.setdefault(i, []).append(lab)

print("=== ROOMS ===")
unit_net = {0:0.0,1:0.0,2:0.0}
for i,r in enumerate(rooms):
    labs = assign.get(i, [])
    desc = ",".join(f"{l['type']}{'/'+str(l['unit']) if 'unit' in l else '(pub)'}" for l in labs) or "UNLABELED"
    print(f"room {i}: area={r.area:.2f}  {desc}")
    for l in labs:
        if 'unit' in l and l['type']!='balcony':
            unit_net[l['unit']] += r.area/len(labs)
print("=== UNIT NET ===")
for k in sorted(unit_net):
    print(f"unit {k}: net={unit_net[k]:.2f} target={prog[k]['net_area']} rooms={prog[k]['rooms']}")

# connectivity via doors
def side_rooms(at, width):
    # find wall direction near door
    p = np.array(at)
    best=None
    for w in walls_xy:
        ls = LineString(w['path'])
        if ls.distance(Point(p)) < 0.06:
            # tangent
            d = ls.interpolate(ls.project(Point(p)))
            # get direction from nearest segment
            coords = w['path']
            for a,b in zip(coords[:-1],coords[1:]):
                seg = LineString([a,b])
                if seg.distance(Point(p))<0.06:
                    v = np.array(b)-np.array(a); v=v/np.linalg.norm(v)
                    best=(v,w['thickness']); break
        if best: break
    if best is None: return None
    v,t = best
    perp = np.array([-v[1],v[0]])
    off = t/2+0.06
    res=[]
    for sgn in (1,-1):
        q = p+sgn*off*perp
        if core.contains(Point(q)): res.append('stair')
        else:
            ri = room_at(q)
            res.append(ri)
    return res

import collections
adj = collections.defaultdict(set)
print("=== DOORS ===")
for d in doors_xy:
    sr = side_rooms(d['at'], d['width'])
    print(d['kind'], d['at'], d['width'], "->", sr)
    if sr and sr[0] is not None and sr[1] is not None:
        adj[sr[0]].add(sr[1]); adj[sr[1]].add(sr[0])

# open-plan (zero thickness) connections
for w in walls_xy:
    if w['thickness']==0:
        coords=w['path']; mid=LineString(coords).interpolate(0.5, normalized=True)
        v=np.array(coords[-1])-np.array(coords[0]); v=v/np.linalg.norm(v)
        perp=np.array([-v[1],v[0]]); p=np.array([mid.x,mid.y])
        a=room_at(p+0.06*perp); b=room_at(p-0.06*perp)
        if a is not None and b is not None:
            adj[a].add(b); adj[b].add(a)

# entrance validity: each entrance door must join a unit space to public corridor or stair
room_unit={}
for i,labs in assign.items():
    for l in labs:
        if 'unit' in l: room_unit[i]=l['unit']
pub = [i for i,labs in assign.items() if any('unit' not in l for l in labs)]
print("=== ENTRANCE VALIDITY ===")
for d in doors_xy:
    if d['kind']!='entrance': continue
    sr=side_rooms(d['at'],d['width'])
    ok=False; detail=[]
    for side in sr:
        if side=='stair': detail.append('stair'); ok=True
        elif side in pub: detail.append('pubcorridor'); ok=True
        elif side in room_unit: detail.append(f"unit{room_unit[side]}")
        else: detail.append(str(side))
    # need at least one public side AND at least one unit side
    has_pub = any(s=='stair' or s in pub for s in sr)
    has_unit = any(s in room_unit for s in sr)
    print(d['at'], detail, "VALID" if (has_pub and has_unit) else "INVALID")

# check each unit reaches stair
# map room->unit
room_unit={}
for i,labs in assign.items():
    for l in labs:
        if 'unit' in l: room_unit[i]=l['unit']
pub = [i for i,labs in assign.items() if any('unit' not in l for l in labs)]
print("public corridor rooms:", pub)
for un in sorted(unit_net):
    start=[i for i,u in room_unit.items() if u==un]
    seen=set(start); stack=list(start); reach=False
    while stack:
        x=stack.pop()
        if x=='stair': reach=True
        for y in adj.get(x,[]):
            if y not in seen: seen.add(y); stack.append(y)
    print(f"unit {un} reaches stair: {reach}")

json.dump({"facade":FAC,"walls":walls_xy,"labels":labels_xy,"doors":doors_xy}, open('/home/agent/work/layout.json','w'), indent=1)
print("wrote layout.json")

# ---- SVG render (xy) ----
S=28
minx,miny,maxx,maxy = poly.bounds
Wd=(maxx-minx)*S+40; Ht=(maxy-miny)*S+40
def X(x): return (x-minx)*S+20
def Y(y): return Ht-((y-miny)*S+20)
def pts(g): return " ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in g.exterior.coords)
ucol={0:"#cfe3ff",1:"#d8f2d0",2:"#ffe6c7",None:"#e9e9e9"}
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd:.0f}" height="{Ht:.0f}">']
svg.append(f'<polygon points="{pts(poly)}" fill="#f7f7f7" stroke="#333" stroke-width="2"/>')
svg.append(f'<polygon points="{pts(interior)}" fill="none" stroke="#bbb" stroke-width="1"/>')
for i,r in enumerate(rooms):
    labs=assign.get(i,[]); un=labs[0]['unit'] if labs and 'unit' in labs[0] else None
    col=ucol.get(un,"#fdd")
    svg.append(f'<polygon points="{pts(r)}" fill="{col}" stroke="#888" stroke-width="0.6"/>')
svg.append(f'<polygon points="{pts(core)}" fill="#999" stroke="#444" stroke-width="1"/>')
for w in walls_xy:
    if w['thickness']>0:
        b=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
        svg.append(f'<polygon points="{pts(b)}" fill="#222"/>')
    else:
        c=w['path']; svg.append(f'<polyline points="{X(c[0][0]):.1f},{Y(c[0][1]):.1f} {X(c[-1][0]):.1f},{Y(c[-1][1]):.1f}" stroke="#222" stroke-width="1" stroke-dasharray="3,2"/>')
for lab in labels_xy:
    x,y=lab['at']; svg.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="9" text-anchor="middle" fill="#111">{lab["type"]}{lab.get("unit","")}</text>')
for d in doors_xy:
    x,y=d['at']; col="#c00" if d['kind']=='entrance' else "#06c"
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{col}"/>')
svg.append('</svg>')
open('/home/agent/work/plan.svg','w').write("\n".join(svg))
print("wrote plan.svg")
