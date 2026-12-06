import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

INP = {"outline": [[0.0, 1.85], [0.0, 19.31], [0.39, 19.31], [4.38, 19.3], [5.82, 19.3], [6.12, 19.31], [6.12, 20.7], [5.94, 20.7], [5.94, 21.33], [6.26, 21.33], [6.26, 21.15], [12.29, 21.15], [12.29, 21.21], [12.5, 21.21], [12.5, 21.15], [18.53, 21.15], [18.53, 21.33], [18.85, 21.33], [18.85, 20.7], [18.68, 20.7], [18.68, 19.31], [24.84, 19.31], [24.84, 18.98], [24.83, 18.98], [24.83, 1.85], [24.66, 1.85], [24.66, 0.0], [0.18, 0.0], [0.18, 1.85]],
 "cores": [{"type": "elevator", "polygon": [[12.54, 10.8], [12.54, 12.46], [14.14, 12.46], [14.14, 10.8]]}, {"type": "staircase", "polygon": [[8.24, 9.09], [8.24, 10.52], [9.69, 10.52], [9.69, 13.68], [12.26, 13.68], [12.26, 10.8], [12.25, 10.8], [12.25, 10.53], [16.74, 10.53], [16.74, 9.09]]}],
 "programme": [{"unit_index": 0, "rooms": 2.5, "net_area": 46}, {"unit_index": 1, "rooms": 3.5, "net_area": 79}, {"unit_index": 2, "rooms": 3.5, "net_area": 73}, {"unit_index": 3, "rooms": 4.5, "net_area": 102}, {"unit_index": 4, "rooms": 2.5, "net_area": 47}]}

L = json.load(open(sys.argv[1]))
outline = Polygon(INP["outline"])
f = L["facade"]
inner = outline.buffer(-f, join_style=2)
facade = outline.difference(inner)
cores = [Polygon(c["polygon"]) for c in INP["cores"]]
wallgeoms = []
zero = []
for w in L["walls"]:
    ls = LineString(w["path"])
    t = w["thickness"]
    if t > 0.45: print("THICK", w)
    if t == 0:
        zero.append(ls.buffer(0.002, cap_style=2, join_style=2))
    else:
        wallgeoms.append(ls.buffer(t/2, cap_style=2, join_style=2))
walls = unary_union(wallgeoms)
free = inner.difference(walls).difference(unary_union(cores))
free2 = free.difference(unary_union(zero)) if zero else free
parts = list(free2.geoms) if hasattr(free2, 'geoms') else [free2]
parts = [p for p in parts if p.area > 0.01]
assigned = {}
units = {}
for i, lab in enumerate(L["labels"]):
    pt = Point(lab["at"])
    hit = [j for j, p in enumerate(parts) if p.contains(pt)]
    if not hit:
        print("LABEL MISS", lab); continue
    j = hit[0]
    if j in assigned: print("DOUBLE LABEL", lab, assigned[j])
    assigned[j] = lab
for j, p in enumerate(parts):
    if j not in assigned:
        print("UNLABELED part area %.2f at %s" % (p.area, p.representative_point().coords[0]))
tot = 0
for j, lab in sorted(assigned.items(), key=lambda kv: (kv[1].get("unit", -1), kv[1]["type"])):
    p = parts[j]
    u = lab.get("unit", -1)
    units.setdefault(u, []).append((lab["type"], p.area))
    tot += p.area
for u, rs in sorted(units.items()):
    net = sum(a for t, a in rs if t != "balcony")
    tgt = next((x["net_area"] for x in INP["programme"] if x["unit_index"] == u), None)
    print("unit", u, "net %.1f target %s" % (net, tgt), " | ".join("%s %.1f" % r for r in rs))
coverage = (tot + walls.intersection(outline).union(facade).area + sum(c.area for c in cores)) / outline.area
print("coverage %.3f" % coverage)
# doors check
for d in L["doors"]:
    pt = Point(d["at"])
    if not walls.buffer(0.01).contains(pt) and not facade.contains(pt):
        print("DOOR NOT IN WALL", d)
# plot
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
def patch(ax, g, **kw):
    gs = g.geoms if hasattr(g, 'geoms') else [g]
    for q in gs:
        verts=[];codes=[]
        for ring in [q.exterior]+list(q.interiors):
            cs=list(ring.coords); verts+=cs; codes+=[MPath.MOVETO]+[MPath.LINETO]*(len(cs)-2)+[MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(verts,codes),**kw))
fig, ax = plt.subplots(figsize=(14, 12))
cols = {0:'#f4c',1:'#4cf',2:'#fc4',3:'#4f8',4:'#c8f',-1:'#ccc'}
patch(ax, walls, color='k'); patch(ax, facade, color='#333')
for c in cores: patch(ax, c, color='#888')
for j, lab in assigned.items():
    p = parts[j]
    patch(ax, p, color=cols[lab.get("unit", -1)], alpha=0.5 if lab["type"]!="balcony" else 0.2)
    c = p.representative_point()
    ax.text(c.x, c.y, "%s\n%.1f" % (lab["type"][:4], p.area), ha='center', va='center', fontsize=7)
for d in L["doors"]:
    ax.plot(*d["at"], 'o', color='red' if d["kind"]=="entrance" else 'blue', ms=5)
ax.set_xlim(-0.5,25.5); ax.set_ylim(-0.5,22)
ax.set_aspect('equal'); ax.grid(True, alpha=0.3)
ax.set_xticks(range(0, 26)); ax.set_yticks(range(0, 23))
plt.savefig(sys.argv[2] if len(sys.argv) > 2 else 'plan.png', dpi=80, bbox_inches='tight')
cores_u = unary_union(cores)
def where(pt):
    for j, p in enumerate(parts):
        if p.contains(pt): 
            l = assigned.get(j); return (l["type"], l.get("unit")) if l else "unlab"
    if cores_u.contains(pt): return "core"
    return None
for d in L["doors"]:
    x, y = d["at"]
    s = set()
    for dx, dy in [(0.3,0),(-0.3,0),(0,0.3),(0,-0.3)]:
        r = where(Point(x+dx, y+dy))
        if r: s.add(r)
    print(d["kind"], d["at"], s)
