import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
FAC=lay['facade']
outline=Polygon(data['outline'])
interior=outline.buffer(-FAC, join_style=2)
cores=[]
for c in data['cores']:
    pg=c['polygon']
    cores.append(Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg))
core_union=unary_union(cores)
wg=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in lay['walls'] if w['thickness']>0]
free=interior.difference(core_union).difference(unary_union(wg))
spaces=[g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>0.05]
assign={}
for lab in lay['labels']:
    pt=Point(lab['at'])
    for i,sp in enumerate(spaces):
        if sp.contains(pt): assign[i]=lab
ext=outline.boundary
print('room sizes + facade access (dist to exterior ~%.2f means window):'%FAC)
for i,sp in enumerate(spaces):
    a=assign.get(i)
    if not a: continue
    t=a['type']; u=a.get('unit','pub')
    d=sp.distance(ext)
    flag=''
    if t in ('living','bedroom','kitchen') and d>FAC+0.05: flag='  <-- NO FACADE!'
    if t=='bedroom' and sp.area<9.5: flag+='  <-- small bed'
    print(f'u{u} {t:10s} area={sp.area:6.2f} facade_dist={d:.2f}{flag}')
# door on wall check
print('door checks:')
for d in lay['doors']:
    pt=Point(d['at']); ok=False
    for w in lay['walls']:
        ls=LineString(w['path'])
        if ls.distance(pt)<=w['thickness']/2+0.02: ok=True;break
    if not ok: print('  DOOR OFF WALL',d)
print('all doors on walls' )
# coordinate precision
bad=[c for w in lay['walls'] for p in w['path'] for c in p if round(c,2)!=c]
print('precision issues:',len(bad))
