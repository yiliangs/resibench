import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import geom, design

def r2(p):
    return [round(p[0],2), round(p[1],2)]

walls = [{"path":[r2(design.to_orig(U,V)) for U,V in path], "thickness":t} for path,t in design.W]
labels = []
for U,V,t,u in design.L:
    d = {"at": r2(design.to_orig(U,V)), "type": t}
    if u is not None: d["unit"] = u
    labels.append(d)
doors = [{"at": r2(design.to_orig(U,V)), "width":w, "kind":k} for U,V,w,k in design.D]
obj = {"facade": design.FAC, "walls": walls, "labels": labels, "doors": doors}
json.dump(obj, open('/home/agent/work/layout.json','w'))
print('wrote layout.json', len(walls),'walls',len(labels),'labels',len(doors),'doors')

# ---- verify in ORIGINAL coordinates from the written file ----
O = Polygon(geom.outline)
cores = [geom.core_poly(c) for c in geom.cores]
CU = unary_union(cores)
fac = obj['facade']
bands, zero = [], []
for w in obj['walls']:
    ls = LineString(w['path']); t=w['thickness']
    if t==0: zero.append(ls)
    else: bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
facade = O.difference(O.buffer(-fac))
free = O.difference(unary_union(bands+[facade]+cores))
lab_region = free
for zl in zero: lab_region = lab_region.difference(zl.buffer(1e-4, cap_style=2))
def regs(p): return [p] if p.geom_type=='Polygon' else [g for g in p.geoms if g.area>1e-6]
rr = regs(lab_region)
assigned={}
miss=[]
for l in obj['labels']:
    pt=Point(l['at'])
    hit=[i for i,r in enumerate(rr) if r.contains(pt)]
    if len(hit)!=1: miss.append((l,hit))
    else: assigned[hit[0]]=l
net={}
for i,r in enumerate(rr):
    if i in assigned:
        l=assigned[i]
        if 'unit' in l: net[l['unit']]=net.get(l['unit'],0)+r.area
print('LABEL MISSES', miss)
print('NET(orig)', {k:round(v,2) for k,v in sorted(net.items())})
# core clearance: walls must not intrude into core interiors
for w,b in zip([w for w in obj['walls'] if w['thickness']>0], bands):
    intr = b.intersection(CU).area
    if intr>0.02: print('WALL INTRUDES CORE', w['path'], round(intr,3))
# connectivity
cuts=[]
for d in obj['doors']:
    U,V=d['at']; w=d['width']; best=None
    for wall in obj['walls']:
        if wall['thickness']==0: continue
        pts=wall['path']; t=wall['thickness']
        for a,b in zip(pts[:-1],pts[1:]):
            if LineString([a,b]).distance(Point(U,V))<t/2+0.03:
                dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
                best=(dx,dy,t); break
        if best: break
    if best is None: print('DOOR OFF WALL', d); continue
    dx,dy,t=best
    cuts.append(LineString([(U-dx*w/2,V-dy*w/2),(U+dx*w/2,V+dy*w/2)]).buffer(t/2+0.03,cap_style=2))
cu=unary_union(cuts)
openfree=O.difference(unary_union([facade]+cores+[b.difference(cu) for b in bands]))
conns=regs(openfree)
def comp(pt):
    for i,c in enumerate(conns):
        if c.contains(Point(pt)): return i
    return None
publab=[l for l in obj['labels'] if l['type']=='corridor' and 'unit' not in l][0]
pub=comp(publab['at'])
uc={}
for l in obj['labels']:
    if 'unit' in l: uc.setdefault(l['unit'],set()).add(comp(l['at']))
print('public comp',pub,'unit comps',{k:sorted(v) for k,v in uc.items()})
# room type counts per unit
from collections import Counter
cnt={}
for l in obj['labels']:
    if 'unit' in l: cnt.setdefault(l['unit'],Counter())[l['type']]+=1
print('counts',{k:dict(v) for k,v in cnt.items()})
