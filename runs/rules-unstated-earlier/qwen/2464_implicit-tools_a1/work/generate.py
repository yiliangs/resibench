import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.affinity import rotate
from shapely.ops import polygonize, unary_union
import itertools
import design
from design import build, to_orig
from analyze import inp, out

design.FAC = 0.6
P = dict(yb=-1.9, corrW=16.1, corrE=21.82, corrT=14.7, e0y=9.45, e1y=9.45,
         hb=10.2, lg0=10.4, a0=13.2, c0=4.7, d0=0.8, h2=14.3, b0=6.1, s0=4.3, w0=2.5,
         k0=17.2, hb1=10.2, h1e=27.0, k1=24.0, d1=27.0, ec=24.3, e0=5.2, e1=1.6,
         v0=6.5, m0=18.2, m1=0.6, w1=4.0)
walls, labels, doors = build(P)

def r2(v): return round(v, 2)
def pt(x,y):
    p = to_orig(Point(x,y))
    return [r2(p.x), r2(p.y)]

obj = {"facade": 0.6, "walls": [], "labels": [], "doors": []}
for path, t in walls:
    obj["walls"].append({"path": [pt(x,y) for x,y in path], "thickness": t})
for (x,y,typ,u) in labels:
    lab = {"at": pt(x,y), "type": typ}
    if u is not None: lab["unit"] = u
    obj["labels"].append(lab)
for (x,y,w,k) in doors:
    obj["doors"].append({"at": pt(x,y), "width": w, "kind": k})

with open('/home/agent/work/layout.json','w') as f:
    json.dump(obj, f)

# ---------- independent verification in ORIGINAL coordinates ----------
FAC = obj["facade"]
outline = Polygon(inp['outline'])
cores = [Polygon(c['polygon']) for c in inp['cores']]
wp, zero = [], []
for w in obj["walls"]:
    ls = LineString(w["path"])
    if w["thickness"] <= 0: zero.append(ls)
    else: wp.append(ls.buffer(w["thickness"]/2, cap_style=2, join_style=2))
facade = outline.difference(outline.buffer(-FAC))
blockers = unary_union(wp + cores + [facade])
free = outline.difference(blockers)
faces = [g for g in polygonize(unary_union([free.boundary]+zero))
         if g.area >= 0.05 and free.covers(g.representative_point())]
labs = [(Point(l["at"]), l["type"], l.get("unit")) for l in obj["labels"]]
fi = []
ua = {}
for f in faces:
    lab = next(((t,u) for p,t,u in labs if f.covers(p)), None)
    fi.append((f,lab))
    if lab and lab[0]!='balcony' and lab[1] is not None:
        ua[lab[1]] = ua.get(lab[1],0)+f.area
# label-clear-of-walls check
bad_labels = [l["at"] for l in obj["labels"] if blockers.covers(Point(l["at"]))]
# connectivity
n=len(fi); adj={i:set() for i in range(n)}
for zl in zero:
    touch=[i for i,(f,_) in enumerate(fi) if f.boundary.distance(zl)<0.03]
    for a,b in itertools.combinations(touch,2): adj[a].add(b); adj[b].add(a)
bad_doors=[]
for d in obj["doors"]:
    pt_=Point(d["at"])
    near=[i for i,(f,_) in enumerate(fi) if f.boundary.distance(pt_)<0.22]
    if len(near)<2: bad_doors.append(d["at"])
    for a,b in itertools.combinations(near,2): adj[a].add(b); adj[b].add(a)
pub=[i for i,(f,l) in enumerate(fi) if l==('corridor',None)]
seen=set(pub); st=list(pub)
while st:
    c=st.pop()
    for nb in adj[c]:
        if nb not in seen: seen.add(nb); st.append(nb)
unreach=[(fi[i][1],round(fi[i][0].area,2)) for i in range(n) if i not in seen and fi[i][1]]
# room counts
from collections import Counter
cnt={0:Counter(),1:Counter()}
for f,l in fi:
    if l and l[1] is not None: cnt[l[1]][l[0]]+=1
print('UNIT NET:', {k:round(v,2) for k,v in ua.items()})
print('room counts:', {u:dict(c) for u,c in cnt.items()})
print('bad labels (in wall):', bad_labels)
print('doors <2 faces:', bad_doors)
print('unreachable:', unreach)
print('unlabeled faces:', sorted([round(f.area,2) for f,l in fi if l is None],reverse=True)[:10])
print('swiss rooms:', {u: round(c['living']+c['bedroom']+0.5*c['kitchen'],1) for u,c in cnt.items()})
for u in (0,1):
    beds=sorted(round(f.area,2) for f,l in fi if l==('bedroom',u))
    liv=round(sum(f.area for f,l in fi if l==('living',u)),2)
    kit=round(sum(f.area for f,l in fi if l==('kitchen',u)),2)
    print(f'unit{u} beds={beds} living={liv} kitchen={kit}')
# entrance doors must link public corridor to the unit
for d in obj["doors"]:
    if d["kind"]=="entrance":
        pt_=Point(d["at"]); near=[fi[i][1] for i in range(n) if fi[i][0].boundary.distance(pt_)<0.22]
        print('entrance', d["at"], '->', near)
