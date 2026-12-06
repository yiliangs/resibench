import sys
exec(open(sys.argv[1]).read())
FAC=0.3
out={"facade":FAC,"walls":[],"labels":[],"doors":[]}
for th,pts in W: out["walls"].append({"path":[list(toG(p)) for p in pts],"thickness":th})
for u,v,typ,un in L:
    e={"at":list(toG((u,v))),"type":typ}
    if un is not None: e["unit"]=un
    out["labels"].append(e)
for u,v,wd,k in D: out["doors"].append({"at":list(toG((u,v))),"width":wd,"kind":k})
json.dump(out,open('layout.json','w'))
# --- check in global coords
O=Polygon(d['outline']); band=O.difference(O.buffer(-FAC,join_style=2))
gcores=[Polygon(c['polygon']) for c in d['cores']]
solids=[band]+gcores; zero=[]
for wl in out["walls"]:
    ls=LineString(wl["path"])
    if wl["thickness"]>0: solids.append(ls.buffer(wl["thickness"]/2,cap_style=2,join_style=2))
    else: zero.append(ls)
S=unary_union(solids)
free=O.difference(S)
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
if zero:
    lines=unary_union([g.exterior for g in geoms]+[i for g in geoms for i in g.interiors]+zero)
    faces=[f for f in polygonize(lines) if free.buffer(1e-6).contains(f.representative_point()) and f.area>1e-4]
    faces=[f.intersection(free) for f in faces]
else: faces=geoms
from collections import defaultdict
areas=defaultdict(float); used=set()
for e in out["labels"]:
    p=Point(e["at"]); hit=[i for i,f in enumerate(faces) if f.contains(p)]
    if not hit: print("LABEL NOT IN SPACE",e); continue
    i=hit[0]
    if i in used: print("DUP",e)
    used.add(i); a=faces[i].area
    print(f'{e["type"]:10s} u{e.get("unit","-")} {a:6.2f}')
    if e["type"]!='balcony' and "unit" in e: areas[e["unit"]]+=a
for i,f in enumerate(faces):
    if i not in used and f.area>0.01: print("unlabeled",round(f.area,3),f.representative_point())
for k in sorted(areas): print('unit',k,round(areas[k],1),d['programme'][k]['net_area'])
cov=O.area-sum(f.area for i,f in enumerate(faces) if i not in used)
print('coverage',cov/O.area)
# door check
labf={}
for e in out["labels"]:
    for i,f in enumerate(faces):
        if f.contains(Point(e["at"])): labf[i]=(e["type"],e.get("unit"))
import numpy as np
for dr in out["doors"]:
    p=np.array(dr["at"]); best=None
    for wl in out["walls"]:
        pts=wl["path"]
        for a,b in zip(pts,pts[1:]):
            a=np.array(a);b=np.array(b); v=b-a; L_=np.linalg.norm(v); tt=np.dot(p-a,v)/L_**2
            dist=np.linalg.norm(a+np.clip(tt,0,1)*v-p)
            if best is None or dist<best[0]: best=(dist,v/L_,wl["thickness"])
    dist,dv,th=best; n=np.array([-dv[1],dv[0]])
    sides=[]
    for sg in (1,-1):
        q=Point(*(p+sg*n*(th/2+0.15)))
        sides.append(next((labf.get(i,'?') for i,f in enumerate(faces) if f.contains(q)),None))
    # check span both sides
    ok=all(next((1 for f in faces if f.contains(Point(*(p+sg*n*(th/2+0.05)+k*dv*dr['width']/2)))),0) for sg in (1,-1) for k in (-1,1))
    print(dr["kind"],round(dist,3),sides,'span ok' if ok else 'SPAN BAD')
for i,f in enumerate(faces):
    for c in gcores:
        if i in labf and labf[i][1] is not None and f.distance(c)<0.02: print("TOUCH core",labf[i],f.distance(c))
print(max(w['thickness'] for w in out['walls']))
