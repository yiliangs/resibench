import json,sys,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
from inp import D
J=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
O=Polygon(D['outline']); f=J['facade']
inner=O.buffer(-f,join_style=2)
cores=[Polygon(k['polygon']) for k in D['cores']]
walls=[];zero=[]
for w in J['walls']:
  ls=LineString(w['path'])
  if w['thickness']>0: walls.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
  else: zero.append(ls)
WU=unary_union(walls)
free=inner.difference(WU).difference(unary_union(cores))
faces=[p for p in polygonize(unary_union([free.boundary]+zero)) if free.contains(p.representative_point())]
lab={}
for i,l in enumerate(J['labels']):
  pt=Point(l['at']); hit=[j for j,p in enumerate(faces) if p.contains(pt)]
  if len(hit)!=1: print('LABEL PROBLEM',l,hit)
  else:
    if hit[0] in lab: print('DOUBLE LABEL',l,J['labels'][lab[hit[0]]])
    lab[hit[0]]=i
units={}
for j,p in enumerate(faces):
  if j not in lab:
    if p.area>0.05: print('unlabeled face area %.2f at'%p.area, p.representative_point().coords[0])
    continue
  l=J['labels'][lab[j]]
  u=l.get('unit','pub')
  units.setdefault(u,[]).append((l['type'],round(p.area,2)))
  # overlap with cores
  for c in cores:
    if p.intersection(c).area>1e-4: print('CORE OVERLAP',l)
    if p.distance(c)<0.005: print('touches core',l['type'],u)
tot=0
for u in sorted(units,key=str):
  a=sum(x[1] for x in units[u]); tot+=a
  tgt=D['programme'][u]['net_area'] if u!='pub' else 0
  print(u,round(a,1),'target',tgt,units[u])
print('total',round(tot,1))
# doors
facelab=lambda j: (J['labels'][lab[j]]['type'],J['labels'][lab[j]].get('unit','pub')) if j in lab else None
for d in J['doors']:
  pt=Point(d['at'])
  # find wall
  best=None
  for w in J['walls']:
    ls=LineString(w['path']); dd=ls.distance(pt)
    if dd<0.02 and w['thickness']>0: best=(w,ls)
  if not best: print('door not on wall',d); continue
  w,ls=best; t=w['thickness']
  # direction
  pr=ls.project(pt); a=ls.interpolate(max(pr-0.01,0)); b=ls.interpolate(min(pr+0.01,ls.length))
  dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n;dy/=n
  sides=[]
  for sg in (1,-1):
    res=[]
    for k in (-0.5,0,0.5):
      q=Point(pt.x+dx*k*d['width']*0.95-sg*dy*(t/2+0.06), pt.y+dy*k*d['width']*0.95+sg*dx*(t/2+0.06))
      hit=[j for j,p in enumerate(faces) if p.buffer(0.001).contains(q)]
      core=[i for i,c in enumerate(cores) if c.contains(q)]
      res.append(facelab(hit[0]) if hit else ('core',D['cores'][core[0]]['type']) if core else None)
    sides.append(res)
  ok=all(r==sides[0][0] for r in sides[0]) and all(r==sides[1][0] for r in sides[1])
  print('door',d['kind'],d['width'],sides[0][1],'<->',sides[1][1],'' if ok else 'PARTIAL '+str(sides))
print('--- facade contact')
for j,p in enumerate(faces):
  if j in lab:
    l=J['labels'][lab[j]]
    if l['type'] in ('living','bedroom','kitchen'):
      ln=p.intersection(inner.exterior.buffer(0.02)).area/0.04
      mn=p.minimum_rotated_rectangle; 
      print(l['type'],l.get('unit'),'facade len %.2f'%ln, 'area %.1f'%p.area)
