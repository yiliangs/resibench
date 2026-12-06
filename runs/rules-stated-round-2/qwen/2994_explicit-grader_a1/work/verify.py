import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, polygonize

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
th=math.radians(25); C,S=math.cos(th),math.sin(th)
def loc(p): return (p[0]*C+p[1]*S,-p[0]*S+p[1]*C)
O=Polygon([loc(p) for p in data['outline']])
cores=[Polygon([loc(p) for p in c['polygon']]) for c in data['cores']]
coreU=unary_union(cores)
FAC=lay['facade']
inner=O.buffer(-FAC,join_style=2)
bands=[]
for w in lay['walls']:
    if w['thickness']<=0: continue
    pts=[loc(p) for p in w['path']]
    bands.append(LineString(pts).buffer(w['thickness']/2+0.001,cap_style=2,join_style=2))
free=inner.difference(coreU).difference(unary_union(bands))
faces=list(polygonize(free))
# assign labels
lab=[]
for l in lay['labels']:
    p=Point(loc(l['at']))
    hit=[f for f in faces if f.contains(p)]
    lab.append((l,hit[0] if hit else None))
# group faces by label face id
from collections import defaultdict
facearea={}
for l,f in lab:
    if f is None: print('LABEL NO FACE',l); continue
    facearea[id(f)]=f.area
# sum per unit
units=defaultdict(float); rooms=defaultdict(list)
for l,f in lab:
    if f is None: continue
    u=l.get('unit')
    if u is not None:
        units[u]+=f.area
        rooms[u].append((l['type'],round(f.area,2)))
for u in sorted(units): print('unit',u,'net',round(units[u],2),rooms[u])
# public corridor area
pub=sum(f.area for l,f in lab if l['type']=='corridor' and l.get('unit') is None and f)
print('public corridor',round(pub,2),'share',round(pub/O.area,4))
# unlabelled faces
labelled={id(f) for l,f in lab if f}
unl=[f for f in faces if id(f) not in labelled and f.area>0.05]
print('unlabelled faces',[(round(f.area,2),tuple(round(v,2) for v in f.centroid.coords[0])) for f in unl])
print('total unlabelled',round(sum(f.area for f in unl),2))
