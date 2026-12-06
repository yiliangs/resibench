import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from geom import INPUT, outline_g, cores as cores_local, to_local

J = json.load(open("/home/agent/work/layout.json"))
outline = outline_g
cores = [Polygon(c["polygon"]) for c in INPUT["cores"]]
facade = J["facade"]
interior = outline.buffer(-facade, join_style=2)

walls = [(LineString(w["path"]), w["thickness"]) for w in J["walls"]]
bufs = [ln.buffer(th/2, cap_style=2, join_style=2) for ln,th in walls if th>0]
solid = unary_union(bufs + cores)
faces = interior.difference(solid)
polys = list(faces.geoms) if hasattr(faces,"geoms") else [faces]
zeros = [ln for ln,th in walls if th==0]
out=[]
for poly in polys:
    parts=[poly]
    for z in zeros:
        np=[]
        for pp in parts:
            if pp.intersects(z):
                r=split(pp,z); np.extend([g for g in r.geoms if g.area>1e-6])
            else: np.append(pp)
        parts=np
    out.extend(parts)
polys=out

tgt={0:86,1:74,2:87,3:73}
tot={}; used=set(); problems=[]
for lab in J["labels"]:
    pt=Point(lab["at"]); hit=None
    for i,p in enumerate(polys):
        if p.contains(pt): hit=i;break
    if hit is None:
        problems.append(("label no face",lab)); continue
    used.add(hit)
    u=lab.get("unit")
    tot[u]=tot.get(u,0)+polys[hit].area
for i,p in enumerate(polys):
    if i not in used and p.area>0.1:
        problems.append(("unlabelled face",round(p.area,3),[round(v,2) for v in p.bounds]))
print("unit totals:")
for u in [0,1,2,3]:
    print(f"  unit{u}: {tot.get(u,0):6.2f} target {tgt[u]} dev {100*(tot.get(u,0)-tgt[u])/tgt[u]:+.1f}%")
print(f"  public: {tot.get(None,0):6.2f}")
facade_band = outline.difference(interior)
cov = unary_union([interior]+bufs+cores+[facade_band])
print("coverage %.2f%%" % (100*cov.intersection(outline).area/outline.area))
# door on wall check
for dr in J["doors"]:
    P=Point(dr["at"])
    if not any(th>0 and ln.distance(P)<=th/2+0.03 for ln,th in walls):
        problems.append(("door off wall",dr))
print("problems:", problems if problems else "NONE")
