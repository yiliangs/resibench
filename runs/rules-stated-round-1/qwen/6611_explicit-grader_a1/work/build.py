import json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

outline_pts = [[17.38,0.02],[13.79,0.0],[13.79,0.28],[9.87,0.25],[9.03,0.25],[5.51,0.23],[5.22,0.22],[5.22,0.38],[4.3,0.37],[1.95,0.36],[1.59,0.35],[1.59,0.43],[0.37,0.42],[0.02,0.42],[0.01,1.51],[0.0,3.64],[0.2,3.64],[0.18,7.03],[0.15,11.2],[0.51,11.2],[0.51,11.02],[5.1,11.05],[5.1,11.23],[7.33,11.24],[8.56,11.25],[10.05,11.26],[10.16,11.26],[13.74,11.28],[13.74,11.22],[13.75,10.93],[13.72,10.93],[13.72,10.6],[13.73,10.19],[17.54,10.22],[18.94,10.22],[20.89,10.24],[22.68,10.25],[22.67,10.63],[22.67,11.39],[25.99,11.41],[26.43,11.41],[31.24,11.44],[31.24,11.22],[32.34,11.22],[35.85,11.24],[35.85,11.45],[36.21,11.45],[36.22,10.29],[36.26,3.79],[36.43,3.79],[36.44,2.85],[36.45,0.68],[34.86,0.67],[34.86,0.46],[34.53,0.46],[34.53,0.54],[32.34,0.52],[31.31,0.52],[31.31,0.39],[29.01,0.37],[27.39,0.36],[26.63,0.36],[23.69,0.34],[22.74,0.33],[22.74,0.06],[20.85,0.04],[18.36,0.03],[18.23,0.03]]
outline = Polygon(outline_pts)
cores = [Polygon([[8.3,5.8],[10.56,5.81],[10.59,0.59],[8.34,0.57]]),
         Polygon([[25.9,5.91],[28.08,5.92],[28.11,0.7],[25.93,0.69]])]
FACADE = 0.3

W = []
def wall(path, t):
    W.append({"path": path, "thickness": t})

# core walls (flush outside core)
wall([[8.24,0.2],[8.2,5.8]], 0.2)          # S1 west, unit0
wall([[8.2,5.9],[10.7,5.91]], 0.2)         # S1 top
wall([[10.69,2.0],[10.66,5.81]], 0.2)       # S1 east upper, unit1
wall([[25.83,2.0],[25.8,5.91]], 0.2)        # S2 west upper, unit2
wall([[25.8,6.01],[28.2,6.02]], 0.2)        # S2 top
wall([[28.21,0.3],[28.18,5.92]], 0.2)
wall([[8.3,0.57],[10.6,0.59]], 0.2)
wall([[25.9,0.69],[28.15,0.7]], 0.2)       # S2 east, unit3
# demising
wall([[8.2,5.8],[8.2,11.3]], 0.2)
wall([[18.3,1.9],[18.3,10.0]], 0.2)
wall([[28.2,5.9],[28.2,11.45]], 0.2)
# corridor north wall
wall([[10.55,2.0],[25.93,2.0]], 0.15)
# unit 0
wall([[4.6,0.4],[4.6,7.6]], 0.1)
wall([[0.3,4.3],[6.4,4.3]], 0.1)
wall([[6.4,2.5],[6.4,6.5]], 0.1)
wall([[4.6,2.5],[6.4,2.5]], 0.1)
wall([[4.6,6.5],[6.4,6.5]], 0.1)
wall([[0.3,7.6],[8.2,7.6]], 0.1)
wall([[6.4,7.6],[6.4,11.0]], 0.0)
# unit 3
wall([[31.7,0.6],[31.7,7.7]], 0.1)
wall([[29.9,4.4],[36.1,4.4]], 0.1)
wall([[29.9,2.6],[29.9,6.6]], 0.1)
wall([[29.9,2.6],[31.7,2.6]], 0.1)
wall([[29.9,6.6],[31.7,6.6]], 0.1)
wall([[28.2,7.7],[36.1,7.7]], 0.1)
wall([[29.9,7.7],[29.9,11.3]], 0.0)
# unit 1
wall([[10.7,6.9],[13.73,6.9]], 0.1)
wall([[12.6,5.4],[12.6,7.5]], 0.1)
wall([[12.6,5.4],[18.3,5.4]], 0.1)
wall([[15.8,5.4],[15.8,10.0]], 0.1)
wall([[12.6,7.5],[15.8,7.5]], 0.1)
wall([[13.73,7.5],[13.73,10.3]], 0.0)
wall([[10.7,5.91],[10.7,11.0]], 0.1)
# unit 2
wall([[22.67,6.9],[25.8,6.9]], 0.1)
wall([[22.67,5.4],[22.67,7.5]], 0.1)
wall([[18.3,5.4],[22.67,5.4]], 0.1)
wall([[20.9,5.4],[20.9,10.0]], 0.1)
wall([[20.9,7.5],[22.67,7.5]], 0.1)
wall([[22.67,7.5],[22.67,10.3]], 0.0)
wall([[25.8,6.02],[25.8,11.15]], 0.1)

L = []
def lab(x, y, t, u=None):
    d = {"at": [x, y], "type": t}
    if u is not None: d["unit"] = u
    L.append(d)

lab(3.2,9.2,"living",0); lab(7.2,9.2,"kitchen",0)
lab(2.4,2.4,"bedroom",0); lab(2.4,6.0,"bedroom",0)
lab(5.5,5.4,"bathroom",0); lab(5.5,3.4,"storeroom",0); lab(7.2,4.5,"corridor",0)
lab(12.0,8.8,"living",1); lab(14.7,8.7,"kitchen",1)
lab(9.4,8.4,"bedroom",1); lab(17.0,7.6,"bedroom",1)
lab(14.2,6.4,"bathroom",1); lab(11.6,3.6,"corridor",1)
lab(24.2,8.8,"living",2); lab(21.8,8.7,"kitchen",2)
lab(27.0,8.5,"bedroom",2); lab(19.6,7.6,"bedroom",2)
lab(21.8,6.4,"bathroom",2); lab(24.8,3.6,"corridor",2)
lab(33.0,9.2,"living",3); lab(29.0,9.2,"kitchen",3)
lab(33.8,2.5,"bedroom",3); lab(33.8,6.0,"bedroom",3)
lab(30.8,5.5,"bathroom",3); lab(30.8,3.5,"storeroom",3); lab(29.0,4.5,"corridor",3)
lab(18.0,1.3,"corridor")

D = []
def door(x, y, w, k):
    D.append({"at": [x, y], "width": w, "kind": k})

door(8.22,1.6,0.95,"entrance"); door(10.68,3.3,0.95,"entrance")
door(25.81,3.3,0.95,"entrance"); door(28.2,1.7,0.95,"entrance")
for x,y,w in [(4.6,1.6,0.85),(4.6,7.0,0.85),(6.4,5.4,0.8),(5.5,2.5,0.8),(5.5,7.6,0.85)]:
    door(x,y,w,"room")
for x,y,w in [(11.6,6.9,0.85),(10.7,8.4,0.85),(14.2,5.4,0.8),(16.9,5.4,0.85)]:
    door(x,y,w,"room")
for x,y,w in [(24.8,6.9,0.85),(25.8,8.5,0.85),(21.8,5.4,0.8),(19.6,5.4,0.85)]:
    door(x,y,w,"room")
for x,y,w in [(31.7,1.7,0.85),(31.7,7.15,0.85),(29.9,5.5,0.8),(30.8,2.6,0.8),(30.8,7.7,0.85)]:
    door(x,y,w,"room")

layout = {"facade": FACADE, "walls": W, "labels": L, "doors": D}
with open("layout.json","w") as f:
    json.dump(layout, f)

# ---- checker ----
facade_band = outline.difference(outline.buffer(-FACADE, join_style=2))
wall_geoms = []
for w in W:
    if w["thickness"] > 0:
        wall_geoms.append(LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2))
walls_u = unary_union(wall_geoms)
core_u = unary_union(cores)

def door_rect(d):
    p = Point(d["at"]); w = d["width"]
    # find wall direction: nearest wall segment
    best = None; bd = 1e9
    for wl in W:
        ls = LineString(wl["path"])
        dist = ls.distance(p)
        if dist < bd:
            bd = dist; best = wl
    ls = LineString(best["path"])
    # project point, get local direction
    pr = ls.project(p)
    eps = 0.01
    a = ls.interpolate(max(0, pr-eps)); b = ls.interpolate(min(ls.length, pr+eps))
    import math
    ang = math.atan2(b.y-a.y, b.x-a.x)
    t = best["thickness"] if best["thickness"]>0 else 0.1
    rect = box(-w/2, -(t/2+0.06), w/2, t/2+0.06)
    rect = affinity.rotate(rect, math.degrees(ang), origin=(0,0))
    rect = affinity.translate(rect, p.x, p.y)
    return rect

doors_u = unary_union([door_rect(d) for d in D])
zero_lines = unary_union([LineString(w["path"]).buffer(0.001, cap_style=2) for w in W if w["thickness"]==0])
solid = unary_union([facade_band, walls_u, core_u, zero_lines])
free = outline.difference(solid)
polys = [g for g in (free.geoms if free.geom_type=="MultiPolygon" else [free]) if g.area > 0.05]

labels = L
net = {i:0.0 for i in range(4)}
rooms = []
print("spaces:", len(polys), "labels:", len(labels))
for g in sorted(polys, key=lambda g:-g.area):
    c = g.representative_point()
    matches = [l for l in labels if g.contains(Point(l["at"]))]
    if len(matches)==1:
        l = matches[0]
        u = l.get("unit")
        print(f"{l['type']:10s} u={u}  area={g.area:6.2f}  bounds={tuple(round(v,2) for v in g.bounds)}")
        if u is not None:
            net[u] += g.area
        rooms.append((l, g))
    else:
        print(f"UNMATCHED area={g.area:6.2f} bounds={tuple(round(v,2) for v in g.bounds)} matches={len(matches)}")
print("net per unit:", {k: round(v,2) for k,v in net.items()})
targets = {0:74,1:67,2:66,3:73}
for i in range(4):
    lo, hi = targets[i]*0.9, targets[i]*1.1
    print(f"unit {i}: net {net[i]:.2f} allowed [{lo:.1f},{hi:.1f}] {'OK' if lo<=net[i]<=hi else 'FAIL'}")
covered = unary_union([facade_band, walls_u, core_u] + [g for _,g in rooms]).area
print(f"coverage {covered/outline.area*100:.2f}%  plate {outline.area:.2f}")
corr = sum(g.area for l,g in rooms if l["type"]=="corridor" and "unit" not in l)
print(f"public corridor {corr:.2f} = {corr/outline.area*100:.2f}% (max 8.7)")
# unused slivers
unused = outline.difference(unary_union([facade_band, walls_u, core_u] + [g for _,g in rooms]))
print(f"unused {unused.area:.2f}")

# ---- connectivity & circulation ----
free2 = outline.difference(unary_union([facade_band, walls_u.difference(doors_u), core_u]))
comps = [g for g in (free2.geoms if free2.geom_type=="MultiPolygon" else [free2]) if g.area>0.05]
def comp_of(pt):
    for i,c in enumerate(comps):
        if c.contains(Point(pt)) or c.distance(Point(pt))<0.02: return i
    return None
room_comp = {}
for l,g in rooms:
    room_comp[l["at"][0],l["at"][1]] = comp_of(g.representative_point())
for u in range(4):
    cs = set(room_comp[l["at"][0],l["at"][1]] for l,g in rooms if l.get("unit")==u)
    print(f"unit {u} components: {cs} {'CONNECTED' if len(cs)==1 else 'DISCONNECTED'}")
    c = comps[list(cs)[0]]
    touch = [i for i,core in enumerate(cores) if c.distance(core)<0.05]
    print(f"  touches cores {touch}")
pub = [g for l,g in rooms if l["type"]=="corridor" and "unit" not in l][0]
pc = comp_of(pub.representative_point())
print("public corridor comp", pc, "touches cores", [i for i,core in enumerate(cores) if comps[pc].distance(core)<0.05])
# room adjacency graph via doors and open (zero) walls
import math
adj = {}
def key(l): return (l["at"][0],l["at"][1])
for d in D:
    r = door_rect(d)
    touch = [l for l,g in rooms if g.intersection(r).area>0.005]
    if len(touch)==2:
        a,b = key(touch[0]),key(touch[1])
        adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    else:
        print("door", d, "touches", [t["type"] for t in touch])
for w in W:
    if w["thickness"]==0:
        ls = LineString(w["path"]); mid = ls.interpolate(0.5, normalized=True)
        a = ls.interpolate(0.49, normalized=True); b = ls.interpolate(0.51, normalized=True)
        ang = math.atan2(b.y-a.y,b.x-a.x)+math.pi/2
        p1 = Point(mid.x+0.05*math.cos(ang), mid.y+0.05*math.sin(ang))
        p2 = Point(mid.x-0.05*math.cos(ang), mid.y-0.05*math.sin(ang))
        t1 = [l for l,g in rooms if g.contains(p1)]; t2 = [l for l,g in rooms if g.contains(p2)]
        if t1 and t2:
            a,b = key(t1[0]),key(t2[0])
            adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
byk = {key(l):l for l,g in rooms}
PUB = {"living","dining","corridor"}
for u in range(4):
    ent = [d for d in D if d["kind"]=="entrance"]
    # find entrance room: door rect touches unit room
    start=None
    for d in ent:
        r=door_rect(d)
        tt=[l for l,g in rooms if l.get("unit")==u and g.intersection(r).area>0.005]
        if tt: start=key(tt[0]); break
    seen={start}; stack=[start]
    while stack:
        k=stack.pop()
        for n in adj.get(k,[]):
            if n not in seen and byk[n].get("unit")==u and byk[n]["type"] in PUB:
                seen.add(n); stack.append(n)
    bad=[]
    for l,g in rooms:
        if l.get("unit")!=u: continue
        if l["type"] in ("balcony","storeroom"): continue
        reached = any(n in seen for n in adj.get(key(l),[]))
        if l["type"]=="bathroom":
            if not reached:
                ok=False
                for n in adj.get(key(l),[]):
                    if byk[n]["type"]=="bedroom":
                        for m in adj.get(n,[]):
                            if byk[m]["type"]=="bathroom" and any(mm in seen for mm in adj.get(m,[])): ok=True
                if not ok: bad.append("bathroom")
        elif not reached:
            bad.append(l["type"])
    print(f"unit {u} entrance into {byk[start]['type']}, rule25 violations: {bad}")
    for l,g in rooms:
        if l.get("unit")==u and l["type"]=="bedroom":
            for n in adj.get(key(l),[]):
                nt=byk[n]["type"]
                if nt not in PUB and nt not in ("bathroom","storeroom","balcony"):
                    print(f"  rule26 FAIL bedroom->{nt}")
