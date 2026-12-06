import sys, json, math
from build import *
def wallgeom(ws, fac, outline):
    gs=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in ws if t>0]
    band=outline.difference(outline.buffer(-fac,join_style=2))
    return unary_union(gs+[band])
def analyse(ol, cores, ws, labs, fac, zero):
    solid=wallgeom(ws,fac,ol)
    free=ol.difference(solid).difference(unary_union(cores))
    # zero thickness lines split
    from shapely.ops import split, polygonize
    lines=[LineString(p) for p,t in ws if t==0]
    if lines:
        merged=unary_union([free.boundary]+lines)
        faces=[f for f in polygonize(merged) if free.contains(f.representative_point())]
    else:
        faces=list(getattr(free,'geoms',[free]))
    res=[]; used=set()
    for p,t,u in labs:
        hit=[i for i,f in enumerate(faces) if f.contains(Point(p))]
        if not hit: res.append((p,t,u,None)); print('LABEL MISS',p,t,u); continue
        i=hit[0]
        if i in used: print('DUP LABEL',p,t,u)
        used.add(i); res.append((p,t,u,faces[i]))
    unl=[f.area for i,f in enumerate(faces) if i not in used and f.area>0.05]
    return res, unl, faces
if __name__=='__main__':
    cores=[Polygon([toL(p) for p in k['polygon']]) for k in D['cores']]
    res,unl,faces=analyse(OL,cores,walls,labels,F,True)
    tot={}
    for p,t,u,f in res:
        if f is None: continue
        print(f"{t:10s} u={u} area={f.area:6.2f} at {tuple(round(x,2) for x in p)}")
        if u is not None and t!='balcony': tot[u]=tot.get(u,0)+f.area
    print('unit totals',{k:round(v,1) for k,v in sorted(tot.items())})
    print('unlabelled',[round(a,2) for a in unl])
