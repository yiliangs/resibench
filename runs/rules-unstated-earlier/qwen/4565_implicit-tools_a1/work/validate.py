import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

d=json.load(open("layout.json"))
outline = [[3.63,8.4],[3.57,8.42],[3.57,8.43],[2.14,8.81],[0.15,9.33],[0.13,9.22],[0.0,9.26],[0.42,10.87],[0.31,10.9],[1.72,16.29],[1.9,16.24],[2.01,16.66],[2.36,18.01],[2.18,18.06],[2.32,18.6],[3.44,22.86],[3.67,22.8],[3.68,22.82],[4.75,22.54],[9.85,21.2],[11.42,20.79],[20.51,18.41],[20.63,18.38],[20.82,18.33],[21.72,18.09],[21.95,18.03],[22.82,17.8],[31.01,15.65],[34.96,14.62],[38.74,13.63],[38.74,13.61],[38.97,13.55],[37.91,9.47],[37.71,8.74],[37.54,8.79],[37.07,7.01],[37.25,6.96],[36.79,5.21],[35.84,1.57],[35.71,1.6],[35.29,0.0],[35.16,0.03],[35.19,0.14],[34.23,0.4],[31.8,1.03],[31.79,0.99],[31.72,1.01],[31.73,1.05],[21.3,3.78],[21.3,3.77],[21.23,3.78],[21.24,3.8],[18.08,4.63],[17.72,4.72],[17.72,4.71],[17.65,4.73],[17.66,4.74],[16.27,5.1],[14.15,5.66],[14.14,5.65],[14.11,5.65],[14.08,5.66],[14.08,5.68],[3.64,8.42]]
cores_raw=[[[16.42,14.78],[15.54,11.41],[14.13,11.78],[14.48,13.11],[14.28,13.17],[9.04,14.54],[9.57,16.57],[13.05,15.66]],[[24.59,10.45],[24.25,9.12],[22.84,9.49],[23.72,12.86],[30.56,11.06],[30.03,9.03],[24.73,10.42],[24.73,10.41]]]
op=Polygon(outline); cores=[Polygon(c) for c in cores_raw]
FAC=d["facade"]; interior=op.buffer(-FAC,join_style=2)
walls=[(LineString(w["path"]),w["thickness"]) for w in d["walls"]]
labels=d["labels"]; doors=d["doors"]

errs=[]
# 1 labels clear of walls & facade, inside interior, outside cores
for lb in labels:
    p=Point(lb["at"])
    if not interior.contains(p): errs.append(f"label {lb} outside interior")
    if any(c.contains(p) for c in cores): errs.append(f"label {lb} inside core")
    for ls,t in walls:
        if t>0 and ls.distance(p)<t/2-1e-6: errs.append(f"label {lb} inside wall")
# 2 doors on a wall
for dr in doors:
    p=Point(dr["at"])
    on=any(ls.distance(p)<=t/2+0.03 for ls,t in walls if t>0)
    if not on: errs.append(f"door {dr} not on wall")
# 3 room counts
from collections import defaultdict
cnt=defaultdict(lambda: defaultdict(int))
for lb in labels:
    if "unit" in lb: cnt[lb["unit"]][lb["type"]]+=1
prog={0:3.5,1:3.5,2:3.5,3:2.5,4:3.5,5:2.5}
for u,r in prog.items():
    nb=2 if r==3.5 else 1
    if cnt[u]["living"]!=1: errs.append(f"unit {u} living {cnt[u]['living']}")
    if cnt[u]["bedroom"]!=nb: errs.append(f"unit {u} bedroom {cnt[u]['bedroom']}!={nb}")
    if cnt[u]["kitchen"]!=1: errs.append(f"unit {u} kitchen {cnt[u]['kitchen']}")
# 4 faces + areas
lines=[interior.exterior]+[c.exterior for c in cores]+[ls for ls,t in walls]
fs=list(polygonize(unary_union(lines)))
wu=unary_union([ls.buffer(t/2,cap_style=2,join_style=2) for ls,t in walls if t>0])
tot=defaultdict(float); multi=[]; unlab=[]
for f in fs:
    rp=f.representative_point()
    if not interior.contains(rp): continue
    if any(c.contains(rp) for c in cores): continue
    net=f.difference(wu).area
    labs=[lb for lb in labels if f.contains(Point(lb["at"]))]
    if len(labs)>1: multi.append((net,[l['type'] for l in labs]))
    if not labs:
        if net>0.3: unlab.append(round(net,2))
        continue
    lb=labs[0]
    if "unit" in lb: tot[lb["unit"]]+=net
targets={0:63,1:63,2:70,3:52,4:70,5:53}
for u in sorted(targets):
    diff=tot[u]-targets[u]
    print(f"unit {u}: net={tot[u]:.2f} target={targets[u]} diff={diff:+.2f} ({100*diff/targets[u]:+.1f}%)")
    if abs(diff)/targets[u]>0.05: errs.append(f"unit {u} area off {diff:+.2f}")
print("multi-label faces:",multi)
print("unlabeled faces >0.3:",unlab)
# 5 connectivity with doors
cuts=[]
for dr in doors:
    p=Point(dr["at"])
    for ls,t in walls:
        if t<=0: continue
        if ls.distance(p)<t/2+0.03:
            pr=ls.project(p); eps=0.01
            p1=ls.interpolate(max(0,pr-eps)); p2=ls.interpolate(min(ls.length,pr+eps))
            dx,dy=p2.x-p1.x,p2.y-p1.y; ln=math.hypot(dx,dy)
            if ln<1e-9: continue
            ang=math.degrees(math.atan2(dy,dx))
            r=affinity.translate(affinity.rotate(box(-dr["width"]/2,-(t/2+0.2),dr["width"]/2,t/2+0.2),ang,origin=(0,0)),p.x,p.y)
            cuts.append(r); break
free=interior.difference(unary_union(cores)).difference(wu.difference(unary_union(cuts)))
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.geom_type=='Polygon']
def ci(pt):
    p=Point(pt)
    for i,c in enumerate(comps):
        if c.contains(p): return i
    return None
for u in range(6):
    cs={ci(lb["at"]) for lb in labels if lb.get("unit")==u}-{None}
    if len(cs)!=1: errs.append(f"unit {u} disconnected ({len(cs)} comps)")
# entrance reaches corridor or core
cor={ci(lb["at"]) for lb in labels if lb["type"]=="corridor" and "unit" not in lb}
for dr in doors:
    if dr["kind"]!="entrance": continue
    # find unit side: nearest unit label component adjacent
    pass
# units entering from corridor should share corridor component
for u in [0,1,2,4]:
    cs={ci(lb["at"]) for lb in labels if lb.get("unit")==u}-{None}
    if not (cs & cor): errs.append(f"unit {u} entrance not linked to public corridor")
print("ERRORS:" if errs else "ALL CHECKS PASSED")
for e in errs: print("  -",e)
