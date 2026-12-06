import json,sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
sys.path.insert(0,'/home/agent/work/tools')
from build import O, CORES
d=json.load(open('/home/agent/work/layout.json'))
out=Polygon(O); inner=out.buffer(-d['facade'],join_style=2)
cores=unary_union([Polygon(c) for c in CORES])
wl=[]
for w in d['walls']:
    if w['thickness']>0: wl.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: wl.append(LineString(w['path']).buffer(0.005,cap_style=2,join_style=2))
walls=unary_union(wl)
free=inner.difference(cores).difference(walls)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
lab={}
for i,l in enumerate(d['labels']):
    p=Point(l['at']); hit=[j for j,q in enumerate(polys) if q.contains(p)]
    if len(hit)!=1: print("LABEL PROBLEM",l,hit); continue
    lab.setdefault(hit[0],[]).append(l)
units={}
for j,q in enumerate(polys):
    if j not in lab:
        if q.area>0.05: print("unlabeled",round(q.area,2),q.representative_point())
        continue
    if len(lab[j])>1: print("MULTI",lab[j])
    l=lab[j][0]; u=l.get('unit','pub')
    print(u,l['type'],round(q.area,2)); units[u]=units.get(u,0)+(q.area if l['type']!='balcony' else 0)
print({k:round(v,1) for k,v in units.items()})
# doors
def which(pt):
    for j,q in enumerate(polys):
        if q.distance(pt)<0.3 and j in lab: yield j
for dr in d['doors']:
    p=Point(dr['at'])
    near=[ (lab[j][0]['type'],lab[j][0].get('unit')) for j,q in enumerate(polys) if j in lab and q.distance(p)<0.2]
    print(dr['kind'],near)
print('---')
for j,q in enumerate(polys):
    if j not in lab: continue
    l=lab[j][0]
    dc=q.distance(cores); df=q.distance(out.exterior)
    if l.get('unit') is None: print('public corridor core dist',round(dc,3))
    elif dc<0.01: print('UNIT TOUCHES CORE',l)
    if l['type'] in('living','bedroom','kitchen') and df>d['facade']+0.02: print('NO FACADE',l)
