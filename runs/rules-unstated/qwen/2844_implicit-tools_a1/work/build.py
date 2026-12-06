import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from frame import loc, glob, DATA, R

F = 0.30
walls, labels, doors = [], [], []
def W(p, th): walls.append((p, th))
def L(a, ty, u=None): labels.append((a, ty, u))
def D(a, w, k): doors.append((a, w, k))

# ===== primary =====
W([[5.40,0.88],[17.25,0.88]], 0.20)                 # unit0 south / corridor north / landing bottom
W([[17.25,0.88],[17.25,1.92],[18.45,1.92]], 0.20)   # niche
W([[11.00,-0.50],[18.45,-0.50]], 0.15)              # corridor south
W([[11.00,-0.50],[11.00,0.88]], 0.15)               # corridor west end
W([[18.45,-4.40],[18.45,6.60]], 0.20)               # unit2 west / core right
W([[15.58,0.88],[15.58,1.78],[15.94,1.78],[15.94,1.94],[15.87,1.94],[15.87,6.29]], 0.20)  # core left

# ===== UNIT 0 (top-west) =====
W([[5.40,2.60],[13.20,2.60]], 0.10)
W([[13.20,2.60],[15.87,2.60]], 0.0)        # kitchen open to its east service part
W([[9.30,2.60],[9.30,6.60]], 0.10)
W([[13.20,2.60],[13.20,6.60]], 0.0)        # living / kitchen open
W([[8.10,0.88],[8.10,2.60]], 0.10)
W([[9.30,0.88],[9.30,2.60]], 0.10)
W([[12.50,0.88],[12.50,2.60]], 0.10)       # hall / kitchen-east
L([7.5,4.5],'bedroom',0); L([11.2,4.5],'living',0); L([14.3,4.5],'kitchen',0)
L([6.9,1.8],'bathroom',0); L([8.7,1.8],'storeroom',0); L([10.9,1.8],'corridor',0); L([14.0,1.8],'dining',0)
D([11.6,0.88],1.0,'entrance'); D([11.0,2.60],0.8,'room'); D([9.30,4.5],0.8,'room')
D([6.9,2.60],0.7,'room'); D([9.30,1.8],0.7,'room'); D([12.50,1.8],0.8,'room')

# ===== UNIT 1 (L-shape bottom) =====
W([[9.00,-4.40],[9.00,0.88]], 0.10)        # bedroom / living (full depth)
W([[13.50,-4.40],[13.50,-0.50]], 0.0)      # living / kitchen open
W([[16.00,-4.40],[16.00,-0.50]], 0.10)     # kitchen / hall+bath
W([[16.00,-2.10],[18.45,-2.10]], 0.10)     # bath / hall
L([7.3,-1.5],'bedroom',1); L([11.5,-2.2],'living',1); L([14.7,-2.2],'kitchen',1)
L([17.2,-1.3],'corridor',1); L([17.2,-3.1],'bathroom',1)
D([17.0,-0.50],1.0,'entrance'); D([16.00,-1.3],0.8,'room'); D([17.2,-2.10],0.7,'room'); D([9.00,-1.2],0.8,'room')

# ===== UNIT 2 (east) =====
W([[18.45,2.00],[25.73,2.00]], 0.10)
W([[21.50,2.00],[21.50,6.60]], 0.10)
W([[18.45,0.50],[25.73,0.50]], 0.10)
W([[23.00,-4.40],[23.00,0.50]], 0.0)
W([[22.50,0.50],[22.50,2.00]], 0.10)
L([20.0,4.2],'bedroom',2); L([23.5,4.2],'bedroom',2); L([20.7,-1.8],'living',2)
L([24.2,-1.8],'kitchen',2); L([20.5,1.25],'corridor',2); L([24.0,1.25],'bathroom',2)
D([18.45,1.40],0.9,'entrance'); D([20.0,2.00],0.8,'room'); D([22.0,2.00],0.8,'room')
D([20.7,0.50],0.8,'room'); D([22.50,1.25],0.7,'room')

# ===== public corridor =====
L([13.0,0.28],'corridor')
D([16.4,0.88],1.0,'room')

def gpath(p): return [glob(q) for q in p]
out = {"facade": F,
       "walls": [{"path": gpath(p), "thickness": th} for p,th in walls],
       "labels": [{"at": glob(a), "type": ty, **({"unit":u} if u is not None else {})} for a,ty,u in labels],
       "doors": [{"at": glob(a), "width": w, "kind": k} for a,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))

outline = Polygon(DATA['outline']); inner = outline.buffer(-F)
facade_band = outline.difference(inner)
cp = []
for c in DATA['cores']:
    pg = c['polygon']
    cp.append(Polygon(pg['exterior'], pg['holes']) if isinstance(pg,dict) else Polygon(pg))
core = unary_union(cp)
wp, sep = [], []
for w in out['walls']:
    ls = LineString(w['path'])
    if w['thickness']<=0: sep.append(ls.buffer(0.0005,cap_style=2,join_style=2))
    else: wp.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
solid = unary_union([facade_band, core, unary_union(wp)])
free = inner.difference(unary_union([solid]+sep))
regions = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
used=set(); report=[]
for reg in regions:
    found=None
    for i,lb in enumerate(out['labels']):
        if reg.contains(Point(lb['at'])): found=(i,lb); break
    cloc = loc(list(reg.centroid.coords)[0])
    if found:
        used.add(found[0]); report.append((found[1]['type'],found[1].get('unit'),round(reg.area,2),cloc))
    else:
        report.append(('UNLABELED',None,round(reg.area,2),cloc))
for r in sorted(report,key=lambda x:(str(x[1]),x[0])): print(r)
for i,lb in enumerate(out['labels']):
    if i not in used: print('LABEL UNUSED:', lb, 'local', loc(lb['at']))
for u in range(3):
    print('unit',u,'net',round(sum(a for ty,uu,a,_ in report if uu==u and ty!='balcony'),2))
covered = unary_union([solid]+regions)
print('coverage', round(covered.area/outline.area*100,2),'%  unlabeled', round(sum(a for ty,_,a,_ in report if ty=='UNLABELED'),2))

# ---- door validation ----
def region_of(pt):
    for reg,info in zip(regions, report):
        if reg.contains(pt): return info
    if core.contains(pt): return ('CORE',None,None,None)
    return ('SOLID',None,None,None)
print('--- doors ---')
for d in out['doors']:
    p = np.array(d['at']); best=None; bd=1e9
    for w in out['walls']:
        ls=LineString(w['path']); dd=ls.distance(Point(p))
        if dd<bd: bd=dd; best=w
    ls=LineString(best['path']); proj=ls.interpolate(ls.project(Point(p)))
    # direction from nearest segment
    coords=list(best['path']); seg=None; sd=1e9
    for a,b in zip(coords[:-1],coords[1:]):
        s=LineString([a,b]); dd=s.distance(Point(p))
        if dd<sd: sd=dd; seg=(np.array(a),np.array(b))
    tangent=(seg[1]-seg[0]); tangent/=np.linalg.norm(tangent)
    normal=np.array([-tangent[1],tangent[0]])
    th=best['thickness']; off=th/2+0.06
    sides=[]
    for sgn in (1,-1):
        q=p+sgn*off*normal
        sides.append(region_of(Point(q)))
    # check width endpoints stay in same regions
    ok=True
    for sgn in (1,-1):
        for wsgn in (1,-1):
            q=p+sgn*off*normal+wsgn*(d['width']/2-0.05)*tangent
            r=region_of(Point(q))
            if (r[0],r[1])!=(sides[0 if sgn==1 else 1][0],sides[0 if sgn==1 else 1][1]): ok=False
    a=(sides[0][0],sides[0][1]); b=(sides[1][0],sides[1][1])
    print(d['kind'], 'w',d['width'],'dist',round(bd,3),'width_ok',ok, a,'<->',b)
