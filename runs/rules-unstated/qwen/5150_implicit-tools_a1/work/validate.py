import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import DATA, OUTLINE, CORES, xy, uv

L = json.load(open('/home/agent/work/layout.json'))
fac = L['facade']
assert fac <= 0.45
def dec_ok(p): return all(round(c,2)==c for c in p)
bands=[]
for w in L['walls']:
    assert w['thickness']<=0.45, w
    assert all(dec_ok(p) for p in w['path'])
    if w['thickness']>0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
wu=unary_union(bands)
fb=OUTLINE.difference(OUTLINE.buffer(-fac))
cu=unary_union(CORES)
free=OUTLINE.difference(fb).difference(wu).difference(cu)
zl=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
if zl: free=free.difference(unary_union([z.buffer(0.0005,cap_style=2) for z in zl]))
cells=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.02]
net={0:0,1:0,2:0}; rooms={0:set(),1:set(),2:set()}
miss=[]
for lab in L['labels']:
    assert dec_ok(lab['at'])
    p=Point(lab['at'])
    assert not wu.contains(p) and not fb.contains(p), lab
    hit=[c for c in cells if c.contains(p)]
    if not hit: miss.append(lab); continue
    a=hit[0].area; u=lab.get('unit')
    if u is not None:
        if lab['type']!='balcony': net[u]+=a
        rooms[u].add(lab['type'])
unused=sum(c.area for c in cells if not any(c.contains(Point(l['at'])) for l in L['labels']))
print('coverage %', round(100*(1-unused/OUTLINE.area),2))
print('net', {k:round(v,1) for k,v in net.items()})
for u in rooms:
    nbed=sum(1 for l in L['labels'] if l.get('unit')==u and l['type']=='bedroom')
    nliv=sum(1 for l in L['labels'] if l.get('unit')==u and l['type']=='living')
    nk=sum(1 for l in L['labels'] if l.get('unit')==u and l['type']=='kitchen')
    print('unit',u,'swiss rooms',nbed+nliv+0.5*nk,'types',sorted(rooms[u]))
print('label misses', miss)
# doors on wall centrelines
wl=[LineString(w['path']) for w in L['walls']]
bad=[]
for d in L['doors']:
    assert dec_ok(d['at'])
    p=Point(d['at'])
    if not any(ls.distance(p)<0.02 for ls in wl): bad.append(d)
print('doors not on centreline', bad)
print('n walls',len(L['walls']),'labels',len(L['labels']),'doors',len(L['doors']))
ent=[d for d in L['doors'] if d['kind']=='entrance']
print('entrances',len(ent))
