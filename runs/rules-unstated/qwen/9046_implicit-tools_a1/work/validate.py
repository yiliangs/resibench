import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
D=json.load(open('/home/agent/work/input.json'))
J=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(D['outline'])
def core_poly(c):
    p=c['polygon']
    if isinstance(p,dict): return Polygon(p['exterior'],p['holes'])
    return Polygon(p)
CORES=unary_union([core_poly(c) for c in D['cores']])
fac=J['facade']
INNER=OUT.buffer(-fac)
facband=OUT.difference(INNER)
ws=[]
maxth=0
for w in J['walls']:
    th=w['thickness']; maxth=max(maxth,th)
    assert th<=0.45, th
    if th>0:
        ws.append(LineString(w['path']).buffer(th/2,cap_style=1))
W=unary_union(ws) if ws else Polygon()
occ=unary_union([W,facband,CORES])
free=OUT.difference(occ)
# coverage: labeled space vs free
labpolys=[]
for l in J['labels']:
    p=Point(l['at'])
    assert not W.contains(p) and not facband.contains(p) and not CORES.contains(p), ('label in wall',l)
    assert OUT.contains(p), ('label outside',l)
# assign each free component to nearest label
comps=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.3]
used=0
for c in comps:
    rp=c.representative_point()
    # nearest label
    best=min(J['labels'],key=lambda l:(l['at'][0]-rp.x)**2+(l['at'][1]-rp.y)**2)
    used+=c.area
cov=used/OUT.area
print('coverage (labeled comps) %',round(cov*100,2))
print('free area',round(free.area,1),'unused',round(OUT.area-used,1))
print('max wall thickness',maxth)
# doors on wall centreline?
bad=0
for d in J['doors']:
    p=Point(d['at'])
    on=False
    for w in J['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path'])
        if ls.distance(p)<=w['thickness']/2+0.03:
            on=True;break
    if not on: bad+=1; print('door off wall',d)
print('doors',len(J['doors']),'off-wall',bad)
# coordinate decimals
def chk(v):
    return abs(v-round(v,2))<1e-9
ok=all(chk(x) for w in J['walls'] for pt in w['path'] for x in pt)
ok=ok and all(chk(x) for l in J['labels'] for x in l['at'])
ok=ok and all(chk(x) for d in J['doors'] for x in d['at'])
print('coords <=2 decimals',ok)
print('facade',fac,'n walls',len(J['walls']),'n labels',len(J['labels']))
# entrance count per unit
import collections
ent=collections.Counter()
for d in J['doors']:
    if d['kind']=='entrance':
        # find unit label nearest
        p=Point(d['at'])
        best=min([l for l in J['labels'] if 'unit' in l],key=lambda l:(l['at'][0]-p.x)**2+(l['at'][1]-p.y)**2)
        ent[best['unit']]+=1
print('entrances per unit',dict(ent))
