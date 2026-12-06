import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout_test.json'))
outline=Polygon(data['outline'])
cores=[Polygon(c['polygon']) for c in data['cores']]
coreU=unary_union(cores)
fac=lay['facade']
facband=outline.difference(outline.buffer(-fac,join_style=2))
wallband=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2) for w in lay['walls'] if w['thickness']>0])
ob=outline.boundary
# labels clear of walls/facade
badlab=[]
for l in lay['labels']:
    p=Point(l['at'])
    if wallband.contains(p) or facband.contains(p) or coreU.contains(p):
        badlab.append(l)
print('labels inside walls/facade/core:',len(badlab))
# doors on a wall centerline (within wall band) ; entrance may be on core boundary
baddoor=[]
for d in lay['doors']:
    p=Point(d['at'])
    onwall=wallband.distance(p)<0.12
    oncore=coreU.boundary.distance(p)<0.12
    if not(onwall or oncore): baddoor.append((d['at'],d['kind']))
print('doors not on wall/core:',baddoor)
# window check: habitable rooms reach facade
th=math.atan2(21.67-20.89,15.28-13.57); C,S=math.cos(th),math.sin(th)
def st(x,y): return (x*C+y*S,-x*S+y*C)
# reconstruct room polys from labels via arrangement
inner=outline.buffer(-fac,join_style=2)
lines=[LineString(w['path']) for w in lay['walls'] if w['thickness']>0]
lines.append(inner.boundary)
for c in cores: lines.append(c.boundary)
from shapely.ops import polygonize
polys=[p for p in polygonize(unary_union(lines)) if inner.contains(p.representative_point())]
nowin=[]
for l in lay['labels']:
    if l['type'] in ('living','bedroom','kitchen','dining'):
        p=Point(l['at'])
        cell=[q for q in polys if q.contains(p)]
        if cell:
            q=cell[0]
            if q.distance(ob)>0.5:  # not reaching facade
                nowin.append((l['type'],l.get('unit'),round(q.distance(ob),2)))
print('habitable rooms without facade access:',nowin)
# thickness limits
print('max wall thickness',max(w['thickness'] for w in lay['walls']),'facade',fac)
# coverage
roomU=unary_union(polys)
cov=unary_union([roomU,coreU,facband,wallband]).intersection(outline)
print('coverage %.2f%%'%(100*cov.area/outline.area))
