import json,sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
o=json.load(open('layout.json'))
P=Polygon(d['outline'])
inner=P.buffer(-o['facade'],join_style=2)
cores=[]
for co in d['cores']:
  p=co['polygon']
  cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
C=unary_union(cores)
ws=[]
for w in o['walls']:
  t=max(w['thickness'],0.002)
  ws.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
WU=unary_union(ws)
free=inner.difference(WU).difference(C)
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
print('spaces',len(polys))
lab={}
area=defaultdict(float)
for l in o['labels']:
  pt=Point(l['at'])
  hits=[i for i,p in enumerate(polys) if p.contains(pt)]
  if len(hits)!=1: print('LABEL BAD',l,hits); continue
  i=hits[0]
  if i in lab: print('DUP label',l,lab[i])
  lab[i]=(l['type'],l.get('unit'))
  a=polys[i].area
  area[l.get('unit')]+=a
  print(f"{l['type']:10s} u={l.get('unit')} a={a:6.2f}")
for i,p in enumerate(polys):
  if i not in lab and p.area>0.05: print('unlabeled',round(p.area,3),p.representative_point())
for u in sorted(area,key=str): print('unit',u,round(area[u],1), [x['net_area'] for x in d['programme'] if x['unit_index']==u])
# doors
for dr in o['doors']:
  pt=Point(dr['at'])
  near=[i for i,p in enumerate(polys) if p.distance(pt)<0.2]
  print('door',dr['kind'],dr['width'],[lab.get(i) for i in near])
