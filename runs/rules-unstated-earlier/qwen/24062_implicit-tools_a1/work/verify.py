import json
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import build2 as b

layout=b.build()
comps,res=b.simulate(layout)
prog={p['unit_index']:p for p in b.DATA['programme']}

# room counts from cells
cnt={}
for n,c in b.CELLS.items():
    u=c['unit']
    if u is None: continue
    cnt.setdefault(u,0)
    if c['type'] in ('living','bedroom'): cnt[u]+=1
    elif c['type']=='kitchen': cnt[u]+=0.5
print('=== room counts ===')
for u in sorted(cnt):
    print(f'unit {u}: {cnt[u]} rooms, target {prog[u]["rooms"]}', 'OK' if cnt[u]==prog[u]['rooms'] else 'MISMATCH')

# areas + min sizes
print('=== areas / min sizes ===')
areas={}
minsizes={}
for lab,area in res:
    u=lab.get('unit')
    if u is None: continue
    areas[u]=areas.get(u,0)+(area or 0)
    minsizes.setdefault(lab['type'],[]).append(area)
for u in sorted(areas):
    tg=prog[u]['net_area']
    print(f'unit {u}: {areas[u]:.2f} / {tg}  ({100*(areas[u]-tg)/tg:+.1f}%)')
for t in ('living','bedroom','kitchen','bathroom'):
    print(t,'min',round(min(minsizes[t]),2),'all',[round(x,1) for x in minsizes[t]])

# door widths
print('=== doors ===')
ent=[d for d in layout['doors'] if d['kind']=='entrance']
print('entrance doors:',len(ent),'widths',[d['width'] for d in ent])
print('min room door width',min(d['width'] for d in layout['doors'] if d['kind']=='room'))

# entrance per unit + connectivity to public corridor
unreach,adj=b.connectivity(layout)
print('unreachable cells:',unreach)
# entrance doors connect unit cell to public corridor cell?
pub=[n for n,c in b.CELLS.items() if c['unit'] is None]
for s,w,wd,k,a in b.DOORS:
    if k!='entrance': continue
    n=np.array([0.,1.]) if a=='s' else np.array([1.,0.])
    mid=np.array([s,w])
    oA=b.occupant(mid+n*0.12); oB=b.occupant(mid-n*0.12)
    print(f'entrance at s={s},w={w}: {oA} <-> {oB}')

# core clearance: wall bands must not overlap cores
print('=== core clearance ===')
bands=[LineString(w['path']).buffer(w['thickness']/2 if w['thickness']>0 else 0.002,cap_style=2,join_style=2) for w in layout['walls']]
U=unary_union(bands)
for c in b.DATA['cores']:
    cp=Polygon(c['polygon'])
    ov=U.intersection(cp).area
    print(c['type'],'wall overlap area',round(ov,4))

# labels clear of walls
print('=== labels in walls? ===')
bad=[l for l in layout['labels'] if U.contains(Point(l['at']))]
print('labels inside wall bands:',len(bad))

# public corridor min width: sample spine perpendicular (w direction) at several s
print('=== corridor width samples (clear) ===')
cores=[Polygon(c['polygon']) for c in b.DATA['cores']]
CU=unary_union(cores)
free=b.INTERIOR_XY.difference(U).difference(CU)
for s in [5.0,7.0,10.6,12.5,14.1,17.8,19.3,21.5]:
    # find corridor component point near spine w10.7
    pt=Point(b.to_xy(s,10.7))
    comp=None
    for c in (free.geoms if hasattr(free,'geoms') else [free]):
        if c.contains(pt): comp=c;break
    if comp is None:
        print(s,'no corridor at w10.7'); continue
    # measure width in w direction through pt
    ln=LineString([b.to_xy(s,9.0),b.to_xy(s,12.5)])
    seg=ln.intersection(comp)
    print(s,'clear width approx',round(seg.length,2))
