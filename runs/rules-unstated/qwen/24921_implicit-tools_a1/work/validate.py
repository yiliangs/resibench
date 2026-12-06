import json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize

D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(D['outline']); CORES=[Polygon(c['polygon']) for c in D['cores']]
F=L['facade']
inner=OUT.buffer(-F,join_style=2)
wp=[]; zl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wp.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
wu=unary_union(wp); cu=unary_union(CORES)
rem=inner.difference(wu).difference(cu)
faces=[p for p in polygonize(unary_union([rem.boundary]+zl)) if rem.contains(p.representative_point())]
ua={0:0,1:0}; pub=0; balc=0; used=0; unl=[]
for f in faces:
    lab=next((x for x in L['labels'] if f.contains(Point(x['at']))),None)
    if lab is None: unl.append(f.area); continue
    used+=f.area
    if lab['type']=='balcony': balc+=f.area
    elif 'unit' in lab: ua[lab['unit']]+=f.area
    else: pub+=f.area
cov=(used+wu.intersection(inner).area+cu.intersection(OUT).area+(OUT.area-inner.area))/OUT.area
print('FROM layout.json:')
print(' unit0 %.2f / 73   unit1 %.2f / 116'%(ua[0],ua[1]))
print(' public %.2f balcony %.2f'%(pub,balc))
print(' coverage %.2f%%  unused %.2f'%(cov*100,sum(unl)))
print(' rooms u0:',sorted(x['type'] for x in L['labels'] if x.get('unit')==0))
print(' rooms u1:',sorted(x['type'] for x in L['labels'] if x.get('unit')==1))
# door on-wall check
bad=[]
for d in L['doors']:
    p=Point(d['at'])
    if not any(w['thickness']>0 and LineString(w['path']).distance(p)<0.011 for w in L['walls']):
        bad.append(d)
print(' doors off centerline:',bad)
print(' entrance doors:',[d for d in L['doors'] if d['kind']=='entrance'])
assert cov>=0.95, 'coverage fail'
assert max(w['thickness'] for w in L['walls'])<=0.45 and F<=0.45
print(' OK')
