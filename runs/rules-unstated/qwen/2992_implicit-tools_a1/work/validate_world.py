import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely.validation import make_valid

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline']); facade=lay['facade']
inner=outline.buffer(-facade)
cores=[Polygon(c['polygon']) for c in data['cores']]
wallpolys=[]
for w in lay['walls']:
    ln=LineString(w['path']); th=w['thickness']
    assert th<=0.45, 'wall too thick'
    wallpolys.append(ln.buffer(max(th,0.004)/2.0,cap_style=2))
assert facade<=0.45
barriers=unary_union([make_valid(w) for w in wallpolys]+[make_valid(c) for c in cores])
spaces=make_valid(inner).difference(barriers)
comps=[g for g in (spaces.geoms if spaces.geom_type!='Polygon' else [spaces]) if g.geom_type=='Polygon' and g.area>0.05]
def cellof(p):
    for c in comps:
        if c.buffer(0.015).contains(p): return c
    return None
ua={}; rc={}
bad=[]
for l in lay['labels']:
    p=Point(l['at']); c=cellof(p)
    if c is None: bad.append(('label no cell',l)); continue
    if barriers.buffer(0.001).contains(p): bad.append(('label in wall',l))
    u=l.get('unit')
    if u is not None:
        ua[u]=ua.get(u,0)+c.area
        rc.setdefault(u,[]).append(l['type'])
# coverage
labeled=unary_union([c for c in comps if any(c.buffer(0.015).contains(Point(l['at'])) for l in lay['labels'])])
unused=make_valid(inner).difference(labeled).difference(barriers)
cov=(outline.area-unused.area)/outline.area
# doors on walls
for d in lay['doors']:
    p=Point(d['at'])
    onwall=any(LineString(w['path']).distance(p)<=w['thickness']/2+0.03 for w in lay['walls'])
    if not onwall: bad.append(('door not on wall',d))
print('WORLD VALIDATION')
print('unit areas',{k:round(v,2) for k,v in ua.items()})
for u,ts in rc.items():
    n=sum(1 for t in ts if t in('living','bedroom','dining'))+0.5*sum(1 for t in ts if t=='kitchen')
    print('unit',u,'room count',n)
print('coverage %',round(cov*100,3),'unused',round(unused.area,3))
print('targets: unit0 73 (2.5), unit1 143 (5.5)')
print('problems:',bad if bad else 'NONE')
