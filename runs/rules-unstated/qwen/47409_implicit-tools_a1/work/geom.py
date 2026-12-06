import json, numpy as np, itertools
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open("/home/agent/work/input.json"))
OUT = Polygon(D["outline"])
p1 = np.array([1.43,44.56]); p2 = np.array([12.54,52.98])
EV = (p2-p1)/np.linalg.norm(p2-p1); EU = np.array([EV[1],-EV[0]]); O=p1
def W(q):
    q=np.asarray(q,float); return O+q[0]*EU+q[1]*EV
def L(p):
    p=np.asarray(p,float)-O; return np.array([p@EU,p@EV])

CORES=[]
for c in D["cores"]:
    p=c["polygon"]
    poly=Polygon(p["exterior"],p["holes"]) if isinstance(p,dict) else Polygon(p)
    CORES.append((c["type"],poly))
CORE_U = unary_union([p for _,p in CORES])

FACADE=0.30
INTER = OUT.buffer(-FACADE, join_style=2)

def build(walls):
    wp=[]; zl=[]
    for w in walls:
        t=w["thickness"]
        ls=LineString(w["path"])
        if t<=0: zl.append(ls); continue
        wp.append(ls.buffer(t/2.0, cap_style=2, join_style=2))
    solids=unary_union(wp+[OUT.difference(INTER), CORE_U])
    free=INTER.difference(solids)
    if zl:
        lines=unary_union([free.boundary]+zl)
        faces=[p for p in polygonize(lines) if free.covers(p.representative_point())]
    else:
        faces=[g for g in (free.geoms if hasattr(free,'geoms') else [free])]
    faces=[f for f in faces if f.area>0.02]
    return faces, solids

def report(walls, labels, doors, verbose=True):
    faces,solids=build(walls)
    # match labels
    res=[]
    used=set()
    for lb in labels:
        pt=Point(lb["at"])
        hit=None
        for i,f in enumerate(faces):
            if f.covers(pt): hit=i;break
        if hit is None:
            res.append((lb,None,0.0)); continue
        used.add(hit)
        res.append((lb,faces[hit],faces[hit].area))
    unlab=[f for i,f in enumerate(faces) if i not in used]
    tot=sum(f.area for f in faces)
    cov=(tot+solids.intersection(OUT).area)/OUT.area
    if verbose:
        print("faces",len(faces),"labelled",len(used),"unlabelled",len(unlab),"coverage %.4f"%cov)
        for f in sorted(unlab,key=lambda g:-g.area)[:12]:
            c=L(np.array(f.centroid.coords[0])); print("  UNLAB area %.2f at local (%.2f,%.2f)"%(f.area,c[0],c[1]))
        per={}
        for lb,f,a in res:
            if f is None: print("  LABEL MISS",lb); continue
            k=lb.get("unit","public")
            per.setdefault(k,[]).append((lb["type"],a))
        for k in sorted(per,key=lambda x:(isinstance(x,str),x)):
            s=sum(a for _,a in per[k])
            print(" unit",k,"net %.2f"%s, [(t,round(a,1)) for t,a in per[k]])
    return res,faces,cov
