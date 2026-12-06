import json,sys
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=json.load(open('inp.json')); L=json.load(open('layout.json'))
O=Polygon(d['outline'])
cores=[]
for cc in d['cores']:
  p=cc['polygon']
  cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
f=L['facade']
band=O.difference(O.buffer(-f,join_style=2))
wl=[]
for w in L['walls']:
  if w['thickness']>0: wl.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
W=unary_union(wl)
free=O.difference(band).difference(W).difference(unary_union(cores))
comps=list(getattr(free,'geoms',[free]))
lab={}
units={}
for lb in L['labels']:
  pt=Point(lb['at'])
  hit=[k for k,g in enumerate(comps) if g.contains(pt)]
  if not hit: print('LABEL MISS',lb); continue
  k=hit[0]
  if k in lab: print('DUP LABEL',lb,lab[k])
  lab[k]=lb
# zero-thickness walls split
zl=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
tot=0; unl=0
spaces=[]
for k,g in enumerate(comps):
  if k not in lab: 
    unl+=g.area
    if g.area>0.05: print('unlabelled',round(g.area,2),g.representative_point())
    continue
for k,lb in lab.items():
  g=comps[k]
  spaces.append((lb,g))
# split open-plan components by zero walls: compute area per label via splitting
from shapely.ops import split
res=[]
for k,lb in lab.items():
  pass
# group labels per component
from collections import defaultdict
pc=defaultdict(list)
for lb in L['labels']:
  pt=Point(lb['at'])
  for k,g in enumerate(comps):
    if g.contains(pt): pc[k].append(lb)
for k,lbs in pc.items():
  g=comps[k]
  if len(lbs)==1:
    res.append((lbs[0],g)); continue
  pieces=[g]
  for z in zl:
    np=[]
    for pc_ in pieces:
      try: np+=list(split(pc_,z).geoms)
      except Exception: np.append(pc_)
    pieces=np
  for lb in lbs:
    pp=[p for p in pieces if p.buffer(1e-6).contains(Point(lb['at']))]
    res.append((lb,pp[0] if pp else None))
for lb,g in res:
  u=lb.get('unit','pub'); units.setdefault(u,0); units[u]+=g.area
  if '-v' in sys.argv: print(u,lb['type'],round(g.area,2), round(g.minimum_rotated_rectangle.length,1))
prog={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(units,key=str): print('unit',u,round(units[u],1),'target',prog.get(u))
cov=unary_union([W,band]+cores+[g for _,g in res if g is not None]).intersection(O).area
print('coverage',round(cov/O.area*100,2),'unlabelled',round(unl,2))
# doors
for dr in L['doors']:
  pt=Point(dr['at'])
  near=[lb for lb,g in res if g is not None and g.distance(pt)<0.2]
  if len(near)<2 and dr['kind']=='room': print('door issue',dr,[ (n.get('unit'),n['type']) for n in near])
  if dr['kind']=='entrance': print('entrance',dr['at'],[(n.get('unit'),n['type']) for n in near])
# plot
fig,ax=plt.subplots(figsize=(14,22))
cols=['#f88','#8f8','#88f','#ff8','#f8f','#8ff']
x,y=O.exterior.xy; ax.fill(x,y,color='k')
for lb,g in res:
  if g is None: continue
  for gg in getattr(g,'geoms',[g]):
    x,y=gg.exterior.xy; ax.fill(x,y,color=cols[lb.get('unit',5)],alpha=1)
  ax.text(lb['at'][0],lb['at'][1],f"{lb['type'][:4]}{lb.get('unit','')}\n{g.area:.1f}",fontsize=8,ha='center')
for cg in cores:
  x,y=cg.exterior.xy; ax.fill(x,y,color='#ccc',hatch='//')
for dr in L['doors']:
  ax.plot(*dr['at'],'o',color='r' if dr['kind']=='entrance' else 'orange',ms=5)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=60,bbox_inches='tight')

# connectivity
import math as _m
spaces=[(lb,g) for lb,g in res if g is not None]
def which(pt):
  for i,(lb,g) in enumerate(spaces):
    if g.buffer(0.02).contains(pt): return i
  for cg in cores:
    if cg.contains(pt): return 'core'
  return None
class GG:
  def __init__(s): s.adj={}
  def add_edge(s,a,b): s.adj.setdefault(a,set()).add(b); s.adj.setdefault(b,set()).add(a)
  def neighbors(s,a): return s.adj.get(a,set())
G=GG()
for dr in L['doors']:
  pt=Point(dr['at']); best=None
  for w in L['walls']:
    ls=LineString(w['path'])
    if ls.distance(pt)<0.03:
      # direction
      p=ls.interpolate(ls.project(pt)); q=ls.interpolate(min(ls.length,ls.project(pt)+0.01)); r_=ls.interpolate(max(0,ls.project(pt)-0.01))
      dx,dy=q.x-r_.x,q.y-r_.y; n=_m.hypot(dx,dy); nx_,ny_=-dy/n,dx/n
      off=w['thickness']/2+0.08
      a=which(Point(pt.x+nx_*off,pt.y+ny_*off)); b=which(Point(pt.x-nx_*off,pt.y-ny_*off))
      # door fits in wall?
      t=ls.project(pt); 
      best=(a,b,w['thickness'])
      break
  if best is None: print('door not on wall',dr); continue
  print('door',dr['kind'],[spaces[x][0]['type']+str(spaces[x][0].get('unit','P')) if isinstance(x,int) else x for x in (best[0],best[1])])
  a,b,t=best
  if a is None or b is None: print('door side missing',dr,a,b); continue
  G.add_edge(a,b)
# open-plan edges: same component labels
for k,lbs in pc.items():
  idx=[i for i,(lb,g) in enumerate(spaces) if lb in lbs]
  for i in idx[1:]: G.add_edge(idx[0],i)
pubs=[i for i,(lb,g) in enumerate(spaces) if 'unit' not in lb]
for i in pubs: G.add_edge('core',i)
comp={'core'}; st=['core']
while st:
  x=st.pop()
  for y in G.neighbors(x):
    if y not in comp: comp.add(y); st.append(y)
for i,(lb,g) in enumerate(spaces):
  if i not in comp: print('UNREACHABLE',lb)
# unit-internal reachability without passing through other units
for i,(lb,g) in enumerate(spaces):
  if 'unit' in lb:
    nb=[spaces[j][0].get('unit','P') if j!='core' else 'core' for j in G.neighbors(i)]
    bad=[x for x in nb if x not in (lb['unit'],'P','core')]
    if bad: print('cross-unit door',lb,bad)
from shapely.affinity import rotate
for lb,g in res:
  if 'unit' not in lb: print('PUB',round(g.area,2),[round(x,2) for x in rotate(g,-a_deg if False else 3.5233,origin=(0,0)).bounds])
for dr in L['doors']:
  pt=Point(dr['at'])
  for w in L['walls']:
    ls=LineString(w['path'])
    if ls.distance(pt)<0.03 and w['thickness']>0:
      t=ls.project(pt)
      q=ls.interpolate(min(ls.length,t+0.01)); r_=ls.interpolate(max(0,t-0.01))
      dx,dy=q.x-r_.x,q.y-r_.y; n=_m.hypot(dx,dy); dx,dy=dx/n,dy/n; nx_,ny_=-dy,dx
      off=w['thickness']/2+0.06
      for sgn in (1,-1):
        c0=which(Point(pt.x+sgn*nx_*off,pt.y+sgn*ny_*off))
        for e in (-1,1):
          h=dr['width']/2+0.03
          p2=Point(pt.x+e*dx*h+sgn*nx_*off,pt.y+e*dy*h+sgn*ny_*off)
          if which(p2)!=c0: print('DOOR CLEARANCE',dr,sgn,e)
      break
