import json, itertools
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import PLATE, COREPOLY, to_xy
import design as d

A, DEM, G, CT, CB = 4.8, 12.2, 21.88, 8.15, 6.40
walls, labels, doors = d.make(A, DEM, G, CT, CB)

facade = PLATE.difference(PLATE.buffer(-d.FAC, join_style=2))
solids = [facade, COREPOLY]
for p, t in walls:
    if t > 0: solids.append(LineString(p).buffer(t/2, cap_style=1, join_style=2))
solid = unary_union(solids)
free = PLATE.difference(solid)
cs = [free] if free.geom_type=='Polygon' else list(free.geoms)
def lab(c):
    for at,typ,un in labels:
        if c.contains(Point(at)): return (typ,un)
    return None

# demising: components of different units / unit-vs-public must be separated by wall (distance>0)
viol=[]
for x,y in itertools.combinations(cs,2):
    lx,ly=lab(x),lab(y)
    if lx is None or ly is None: continue
    ux,uy=lx[1],ly[1]
    if ux!=uy and x.distance(y)<0.02:
        viol.append((lx,ly,round(x.distance(y),3)))
print('demising violations:', viol)

# door kind check: entrance must join public+unit; room must join same unit (or open plan)
def drect(at,w,dr):
    dr=np.array(dr,float); dr/=np.linalg.norm(dr); n=np.array([-dr[1],dr[0]]); p=np.array(at); L=0.5
    return Polygon([p+dr*w/2+n*L/2,p+dr*w/2-n*L/2,p-dr*w/2-n*L/2,p-dr*w/2+n*L/2])
for at,w,k,dr in doors:
    r=drect(at,w,dr); touch=[lab(c) for c in cs if c.intersects(r)]
    units=set(t[1] for t in touch if t)
    if k=='entrance':
        if not (None in units and len(units)>=2): print('BAD entrance', at, touch)
    else:
        if len(units)>1 or (None in units): print('BAD room door', at, touch)

# facade daylight for habitable rooms
for c in cs:
    L=lab(c)
    if L and L[0] in ('living','bedroom','kitchen'):
        if c.distance(facade)>0.05:
            print('NO DAYLIGHT', L, [round(v,2) for v in c.centroid.coords[0]])

# areas
ua={0:0.,1:0.}; pub=0.
for c in cs:
    L=lab(c)
    if L is None: continue
    if L[1] is None: pub+=c.area
    else: ua[L[1]]+=c.area
print('unit0',round(ua[0],2),'unit1',round(ua[1],2),'public',round(pub,2))

# ---- emit JSON in world coords ----
def r2(p): return [round(float(p[0]),2), round(float(p[1]),2)]
out={'facade': d.FAC, 'walls':[], 'labels':[], 'doors':[]}
for p,t in walls:
    out['walls'].append({'path':[r2(to_xy(q)) for q in p], 'thickness':round(t,2)})
for at,typ,un in labels:
    o={'at':r2(to_xy(at)),'type':typ}
    if un is not None: o['unit']=un
    out['labels'].append(o)
for at,w,k,dr in doors:
    out['doors'].append({'at':r2(to_xy(at)),'width':round(w,2),'kind':k})
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)
print('wrote layout.json: walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
