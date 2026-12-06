import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import polygonize, unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

core_solid = unary_union([core_poly(c) for c in DATA['cores']])
FACADE = 0.3
coords = list(outline.exterior.coords)

def xat(y):
    xs = []
    for (x1,y1),(x2,y2) in zip(coords, coords[1:]):
        if y1 == y2 == y: xs.extend([x1,x2])
        elif (y1-y)*(y2-y) < 0: xs.append(x1+(x2-x1)*(y-y1)/(y2-y1))
        elif y1 == y: xs.append(x1)
    return min(xs), max(xs)

def yat(x):
    ys = []
    for (x1,y1),(x2,y2) in zip(coords, coords[1:]):
        if x1 == x2 == x: ys.extend([y1,y2])
        elif (x1-x)*(x2-x) < 0: ys.append(y1+(y2-y1)*(x-x1)/(x2-x1))
        elif x1 == x: ys.append(y1)
    return min(ys), max(ys)

W, L, D = [], [], []
def wall(path, t):
    W.append({"path": [[round(x,2),round(y,2)] for x,y in path], "thickness": t})
def hw(y, x0, x1, t):
    xl, xr = xat(y)
    wall([[xl+0.1 if x0 is None else x0, y],[xr-0.1 if x1 is None else x1, y]], t)
def vw(x, y0, y1, t):
    yb, yt = yat(x)
    wall([[x, yb+0.1 if y0 is None else y0],[x, yt-0.1 if y1 is None else y1]], t)
def lab(x,y,t,u=None):
    d = {"at":[round(x,2),round(y,2)], "type":t}
    if u is not None: d["unit"]=u
    L.append(d)
def door(x,y,w,k):
    D.append({"at":[round(x,2),round(y,2)], "width":w, "kind":k})

YS = 8.4; YN = 21.6; YSTEP = 21.1
XW0, XW1 = 9.94, 10.61
XE0, XE1 = 18.3, 17.95
XSPLIT = 14.6; NSPLIT = 14.0

def xwest(y):
    return XW0 + (XW1-XW0)*(y-YS)/(19.9-YS) if y <= 19.9 else XW1
def xeast(y):
    return XE0 + (XE1-XE0)*(y-9.3)/(19.9-9.3) if y <= 19.9 else XE1

# ---- ring / dividers ----
hw(YS, None, 18.3, 0.2)                      # south demising
hw(9.3, 18.3, None, 0.2)                     # SE bump north line
vw(18.3, YS, 9.3, 0.2)
hw(YN, XW1, 17.95, 0.2)                      # north demising
hw(21.0, 17.95, None, 0.2)                   # NE bump south line
hw(YSTEP, None, XW1, 0.2)                    # NW step
wall([[XW0,YS],[XW1,19.9],[XW1,YN]], 0.2)     # west ring wall
wall([[XE0,9.3],[XE1,19.9],[XE1,YN]], 0.2)    # east ring wall
st = DATA['cores'][0]['polygon']['exterior']
wall(st+[st[0]], 0.15)                        # core wall
vw(XSPLIT, None, YS, 0.2)                     # south divider
vw(NSPLIT, YN, None, 0.2)                     # north divider

# ---- unit 3: west middle, 4.5 ----
A, B = 6.0, 7.2
wall([[A,YS],[A,19.0]], 0.15); wall([[A,19.0],[A,YN]], 0.0)
wall([[B,YS],[B,10.8]], 0.1); wall([[B,13.6],[B,19.0]], 0.1)
for y in (11.2, 14.0, 16.8): hw(y, None, A, 0.1)
for y in (10.8, 13.6, 16.4): wall([[B,y],[xwest(y),y]], 0.1)
wall([[A,19.0],[xwest(19.0),19.0]], 0.1)
lab(3.8,9.8,'bedroom',3); lab(3.9,12.6,'bedroom',3); lab(4.0,15.4,'bedroom',3)
lab(4.0,19.0,'living',3); lab(8.8,20.3,'kitchen',3)
lab(6.6,14.5,'corridor',3)
lab(8.9,9.6,'bathroom',3); lab(8.9,15.0,'storeroom',3); lab(9.0,17.7,'bathroom',3)
door(xwest(12.0),12.0,1.0,'entrance')
for y in (9.8,12.6,15.4,18.0): door(A,y,0.8,'room')
for y in (9.6,15.0,17.7): door(B,y,0.7,'room')

# ---- unit 0: east middle, 3.5 ----
A1, B1 = 20.6, 22.0
Y0S, Y0N = 9.3, 21.0
wall([[A1,Y0S],[A1,11.1]], 0.1); wall([[A1,13.6],[A1,Y0N]], 0.1)
wall([[B1,Y0S],[B1,Y0N]], 0.15)
for y in (11.8, 14.6, 19.0): hw(y, B1, None, 0.1)
for y in (11.1, 13.6, 16.4, 19.0): wall([[xeast(y),y],[A1,y]], 0.1)
lab(24.2,10.4,'bedroom',0); lab(24.2,13.2,'bedroom',0)
lab(24.2,16.8,'living',0); lab(24.2,20.0,'kitchen',0)
lab(21.3,15.0,'corridor',0)
lab(19.5,10.2,'bathroom',0); lab(19.5,15.0,'storeroom',0)
lab(19.4,17.7,'bathroom',0); lab(19.4,20.0,'storeroom',0)
door(xeast(12.0),12.0,1.0,'entrance')
for y in (10.4,13.2,16.8,20.0): door(B1,y,0.8,'room')
for y in (10.2,15.0,17.7,20.0): door(A1,y,0.8,'room')

# ---- unit 1: SW, 3.5 ----
hw(4.8, None, 10.7, 0.1)
wall([[0.5,5.8],[8.6,5.8]], 0.1)
wall([[10.7,5.8],[XSPLIT,5.8]], 0.1)
vw(6.5, None, 4.8, 0.1)
vw(10.7, None, 5.8, 0.1)
for x in (4.8, 7.0, 8.6, 11.6): vw(x, 5.8, YS, 0.1)
lab(4.4,3.0,'bedroom',1); lab(8.6,3.0,'bedroom',1)
lab(12.3,3.0,'living',1); lab(2.8,7.0,'kitchen',1)
lab(5.9,7.0,'bathroom',1); lab(7.8,7.0,'storeroom',1)
lab(10.0,7.0,'corridor',1); lab(12.7,7.0,'storeroom',1)
door(10.5,YS,1.0,'entrance')
door(4.4,4.8,0.8,'room'); door(8.6,4.8,0.8,'room')
door(2.5,5.8,0.8,'room'); door(5.9,5.8,0.8,'room'); door(7.8,5.8,0.8,'room')
door(11.2,5.8,0.8,'room'); door(11.6,7.0,0.8,'room')

# ---- unit 4: SE, 2.5 ----
P4 = 21.2
vw(P4, None, YS, 0.15)
wall([[XSPLIT,4.8],[P4,4.8]], 0.1)
wall([[17.9,6.0],[P4,6.0]], 0.1)
vw(17.0, None, 4.8, 0.1)
vw(17.9, 6.0, YS, 0.1)
hw(5.8, P4, None, 0.1)
wall([[18.3,YS],[P4,YS]], 0.15)
lab(15.8,2.4,'kitchen',4); lab(19.0,2.4,'bedroom',4)
lab(23.2,2.8,'living',4); lab(15.8,6.6,'corridor',4)
lab(19.5,7.2,'bathroom',4); lab(23.2,7.2,'storeroom',4)
door(16.5,YS,1.0,'entrance')
door(15.8,4.8,0.8,'room'); door(17.5,4.8,0.8,'room')
door(19.5,6.0,0.7,'room'); door(P4,5.4,0.9,'room'); door(23.0,5.8,0.7,'room')

# ---- unit 2: NW, 3.5 ----
L2 = 11.6
hw(23.4, None, 5.6, 0.1)
hw(24.8, None, L2, 0.1)
vw(3.4, YSTEP, 23.4, 0.1); vw(5.6, YSTEP, 23.4, 0.1)
vw(4.0, 24.8, None, 0.1); vw(7.6, 24.8, None, 0.1)
vw(L2, YN, None, 0.1)
lab(3.3,26.5,'kitchen',2); lab(5.8,27.0,'bedroom',2)
lab(9.3,27.0,'bedroom',2); lab(12.9,25.5,'living',2)
lab(2.0,22.5,'bathroom',2); lab(4.5,22.5,'storeroom',2)
lab(8.5,22.5,'corridor',2)
door(11.1,YN,0.85,'entrance')
door(2.2,23.4,0.7,'room'); door(4.5,23.4,0.7,'room')
door(3.6,24.8,0.8,'room'); door(5.8,24.8,0.8,'room'); door(9.3,24.8,0.8,'room')
door(L2,24.1,0.9,'room')

# ---- unit 5: NE, 2.5 ----
hw(22.7, NSPLIT, 16.2, 0.1)
hw(22.7, 18.0, None, 0.1)
vw(16.2, 22.7, None, 0.1); vw(18.0, 22.7, None, 0.1)
wall([[NSPLIT,25.1],[16.2,25.1]], 0.1)
vw(21.2, 22.7, None, 0.1); vw(24.4, 22.7, None, 0.1)
lab(21.0,22.1,'corridor',5)
lab(15.1,23.9,'storeroom',5); lab(15.1,26.5,'bathroom',5)
lab(19.6,25.5,'kitchen',5); lab(22.8,25.5,'living',5)
lab(25.8,25.5,'bedroom',5)
door(16.5,YN,1.0,'entrance')
door(15.1,22.7,0.7,'room'); door(19.6,22.7,0.8,'room')
door(22.8,22.7,0.9,'room'); door(25.8,22.7,0.8,'room')
door(16.2,26.5,0.7,'room')

# ---- public corridor + stair ----
lab(13.5,9.0,'corridor')
door(15.51,19.56,1.1,'room')

# ---------------- compute ----------------
facade_band = outline.difference(outline.buffer(-FACADE))
bands = [facade_band]; zero_lines = []
for w in W:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        bands.append(ls.buffer(w['thickness']/2, cap_style=3, join_style=2))
    else:
        zero_lines.append(ls)
solid = unary_union(bands + [core_solid]).intersection(outline)
free = outline.difference(solid)
regions = [p for p in polygonize(unary_union([free.boundary]+zero_lines))
           if free.contains(p.representative_point())]

print("free", round(free.area,2), "regions", len(regions))
unit_areas = {}; unlabeled = []
for p in regions:
    hit = next((l for l in L if p.contains(Point(l['at']))), None)
    rp = p.representative_point()
    if hit is None:
        unlabeled.append((round(p.area,2), [round(rp.x,2), round(rp.y,2)])); continue
    u = hit.get('unit')
    unit_areas.setdefault(u, []).append((hit['type'], round(p.area,2)))
    print(f"unit={u} {hit['type']:10s} area={p.area:7.2f} label={hit['at']}")
print("UNLABELED:", unlabeled)
targets = {p['unit_index']: p['net_area'] for p in DATA['programme']}
for u in sorted(targets):
    tot = sum(a for _,a in unit_areas.get(u,[]))
    print(f"unit {u}: net={tot:.2f} target={targets[u]} diff={tot-targets[u]:+.2f}")
print("public corridor:", round(sum(a for _,a in unit_areas.get(None,[])),2))
json.dump({"facade":FACADE,"walls":W,"labels":L,"doors":D}, open('/home/agent/work/layout.json','w'), indent=1)
