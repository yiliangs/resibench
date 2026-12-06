import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from tf import d, to_l, to_g
FAC=0.3
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(p,typ,unit=None): labels.append((p,typ,unit))
def D(p,w,kind='room'): doors.append((p,w,kind))

def ring(poly, off=0.06, t=0.1):
    P=Polygon(poly).buffer(off, join_style=2)
    W(list(P.exterior.coords), t)

# ---------- unit generator in x' frame ----------
def unit(idx, rooms, s, sign, ts, xfar, vb, vt, h1, h2, ve, Wd, wl, xb, xba, kw, kd,
         h1start=None, h2start=None, bed_door=1.3, ldoor=None, top='stair', xfar_top=None, ve_w=1.0, store=None):
    U=lambda x,v:(s+sign*x, v)
    x0=-ts/2
    W([U(h1start if h1start is not None else x0,h1),U(xfar,h1)],0.15)
    W([U(h2start if h2start is not None else x0,h2),U(xfar,h2)],0.15)
    # bath wall
    W([U(xba,h1),U(xba,h2)],0.12)
    xft = xfar_top if xfar_top is not None else xfar
    if top=='stair':
        lx=wl
        W([U(lx,h2),U(lx,vt)],0.2)
        xk=Wd-kw
        W([U(xk,h2),U(xk,h2+kd),U(xft,h2+kd)],0)
        kc=U(xk+kw/2,h2+kd/2); lc=U(wl/2,(h2+vt)/2); livc=U((wl+xk)/2,vt-1.5)
    else:
        lx=Wd-wl
        W([U(lx,h2),U(lx,vt)],0.2)
        W([U(x0,h2+kd),U(kw,h2+kd),U(kw,h2)],0)
        kc=U(kw/2,h2+kd/2); lc=U(lx+wl/2,(h2+vt)/2); livc=U((kw+lx)/2,vt-1.5)
    vbm=(vb+h1)/2; vmm=(h1+h2)/2
    if rooms==3.5:
        W([U(xb,vb),U(xb,h1)],0.12)
        L(U(xb/2,vbm),'bedroom',idx); L(U((xb+Wd)/2,vbm),'bedroom',idx)
        D(U(bed_door,h1),0.8); D(U(xb+0.6,h1),0.8)
    else:
        W([U(xb,vb),U(xb,h1)],0.2)
        L(U(xb/2,vbm),'bedroom',idx); L(U((xb+Wd)/2,vbm),'balcony',idx)
        D(U(bed_door,h1),0.8); D(U(xb,vbm+0.3),0.9)
    if store:
        xs,hs=store
        W([U(xs,h1),U(xs,h1+hs),U(xba,h1+hs)],0.1)
        L(U((xs+xba)/2,h1+hs/2),'storeroom',idx); D(U(xs,h1+hs/2),0.7)
        L(U(xs/2,vmm),'corridor',idx); L(U((xba+Wd)/2,vmm),'bathroom',idx)
        D(U(xba,(h1+hs+h2)/2),0.8)
    else:
        L(U(xba/2,vmm),'corridor',idx); L(U((xba+Wd)/2,vmm),'bathroom',idx)
        D(U(xba,vmm),0.8)
    D(U(x0,ve),ve_w,'entrance')
    L(lc,'balcony',idx); L(kc,'kitchen',idx); L(livc,'living',idx)
    D(U(ldoor,h2),0.8)
    D(U(lx,vt-1.6),0.9)

exec(open('plan.py').read())

# ---------- evaluate ----------
outl=Polygon([to_l(p) for p in d['outline']])
inner=outl.buffer(-FAC, join_style=2)
cores=[Polygon([to_l(p) for p in k['polygon']]) for k in d['cores']]
solids=[]
lines=[]
for path,t in walls:
    ls=LineString(path)
    solids.append(ls.buffer(max(t,0.002)/2, cap_style=2, join_style=2))
free=inner.difference(unary_union(solids+cores))
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
used=set()
res=[]
for (p,typ,u) in labels:
    pt=Point(p)
    hit=[i for i,q in enumerate(polys) if q.contains(pt)]
    if not hit: print('LABEL MISS',p,typ,u); continue
    i=hit[0]
    if i in used: print('DUP LABEL',p,typ,u)
    used.add(i)
    a=polys[i].area
    res.append((u,typ,round(a,1)))
    if typ!='balcony' and u is not None: tot[u]=tot.get(u,0)+a
for r in res: print(r)
for i,q in enumerate(polys):
    if i not in used and q.area>0.05: print('UNLABELED',round(q.area,2),[round(c,1) for c in q.centroid.coords[0]])
prog={p['unit_index']:p['net_area'] for p in d['programme']} if 'programme' in d else {}
for u in sorted(tot): print('unit',u,round(tot[u],1))
# doors check: door point inside some wall
for (p,w,k) in doors:
    if not any(s.buffer(0.01).contains(Point(p)) for s in solids): print('DOOR NOT IN WALL',p)
# output
out={"facade":FAC,"walls":[{"path":[[round(c,2) for c in to_g(q)] for q in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=[round(c,2) for c in to_g(p)],type=typ,**({"unit":u} if u is not None else {})) for p,typ,u in labels],
 "doors":[{"at":[round(c,2) for c in to_g(p)],"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'))
import pickle; pickle.dump((outl,inner,cores,solids,polys,labels,doors),open('state.pkl','wb'))
