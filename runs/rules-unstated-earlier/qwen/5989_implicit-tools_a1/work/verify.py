import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union, polygonize
from collections import defaultdict

D=json.load(open('/home/agent/work/input.json'))
O=json.load(open('/home/agent/work/layout.json'))
assert set(O)>={'facade','walls','labels','doors'}
outline=Polygon(D['outline']); interior=outline.buffer(-O['facade'],join_style=2)
cores=[]
for c in D['cores']:
    pg=c['polygon']; cores.append(Polygon(pg['exterior']) if isinstance(pg,dict) else Polygon(pg))
# coordinate precision check
def chk(p):
    assert abs(p[0]*100-round(p[0]*100))<1e-6 and abs(p[1]*100-round(p[1]*100))<1e-6, p
for w in O['walls']:
    for p in w['path']: chk(p)
for l in O['labels']: chk(l['at'])
for d in O['doors']: chk(d['at'])
bands=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in O['walls'] if w['thickness']>0]
free=interior.difference(unary_union(bands+cores))
zero=[LineString(w['path']) for w in O['walls'] if w['thickness']==0]
def cells_of(poly):
    ml=unary_union([poly.exterior]+list(poly.interiors)+zero)
    return [g for g in polygonize(ml) if poly.contains(g.representative_point())]
polys=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
cells=[]
for p in polys: cells+=cells_of(p)
lab_cell={}
problems=[]
for l in O['labels']:
    P=Point(l['at']); hit=[i for i,c in enumerate(cells) if c.contains(P)]
    if not hit: problems.append(('label not in cell',l))
    else:
        if hit[0] in lab_cell: problems.append(('multi label',hit[0]))
        lab_cell[hit[0]]=(l['type'],l.get('unit'))
# rooms over cores?
for i,c in enumerate(cells):
    for cp in cores:
        if c.intersection(cp).area>0.01: problems.append(('room over core',i))
unit_area=defaultdict(float)
for i,(ty,un) in lab_cell.items():
    if un is not None and ty!='balcony': unit_area[un]+=cells[i].area
targets={p['unit_index']:p['net_area'] for p in D['programme']}
print('UNIT AREAS (from layout.json):')
maxerr=0
for un in sorted(targets):
    a=unit_area[un]; e=100*(a-targets[un])/targets[un]; maxerr=max(maxerr,abs(e))
    print(f'  unit {un}: {a:6.2f} / {targets[un]} ({e:+.1f}%)')
print(f'max abs error {maxerr:.2f}%  total {sum(unit_area.values()):.2f}/{sum(targets.values())}')
# room counts
prog={p['unit_index']:p['rooms'] for p in D['programme']}
for un in sorted(targets):
    tys=[ty for ty,u in lab_cell.values() if u==un]
    n=tys.count('living')+tys.count('bedroom')+tys.count('dining')
    assert n==prog[un]-0.5 and tys.count('kitchen')==1, (un,tys)
print('room counts OK')
# connectivity via doors
def cell_at(pt):
    P=Point(pt)
    for i,c in enumerate(cells):
        if c.contains(P): return ('c',i)
    for j,cp in enumerate(cores):
        if cp.contains(P): return ('k',j)
    return None
adj=defaultdict(set); doorbad=[]
for d in O['doors']:
    pt=d['at']; P=Point(pt); best=None
    for w in O['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path'])
        if ls.distance(P)<=w['thickness']/2+0.03:
            s=ls.project(P); p1=ls.interpolate(max(0,s-0.05)); p2=ls.interpolate(min(ls.length,s+0.05))
            tx,ty=p2.x-p1.x,p2.y-p1.y; L=math.hypot(tx,ty) or 1
            best=(w['thickness'],-ty/L,tx/L); break
    if not best: doorbad.append(('no wall',pt)); continue
    t,nx,ny=best; off=t/2+0.12
    a=cell_at((pt[0]+nx*off,pt[1]+ny*off)); b=cell_at((pt[0]-nx*off,pt[1]-ny*off))
    if not a or not b or a==b: doorbad.append(('bad sides',pt,a,b)); continue
    adj[a].add(b); adj[b].add(a)
def reach(s):
    seen={s}; st=[s]
    while st:
        n=st.pop()
        for m in adj[n]:
            if m not in seen: seen.add(m); st.append(m)
    return seen
corr=[i for i,(ty,u) in lab_cell.items() if ty=='corridor' and u is None]
r=reach(('c',corr[0]))
stairs=[j for j,cp in enumerate(cores) if cp.area>10]
print('corridor->stairs:',[('k',j) in r for j in stairs])
for un in sorted(targets):
    rooms=[i for i,(ty,u) in lab_cell.items() if u==un]
    rr=reach(('c',rooms[0]))
    assert all(('c',i) in rr for i in rooms), ('disconnected',un)
print('all units connected; door problems:',doorbad)
print('label/room problems:',problems)
print('entrance doors:',sum(1 for d in O['doors'] if d['kind']=='entrance'))
print('VALID' if not problems and not doorbad and maxerr<5 else 'CHECK')
