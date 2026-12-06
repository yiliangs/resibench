import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from collections import deque

inp=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(inp['outline'])
fac=L['facade']
inner=outline.buffer(-fac, join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in inp['cores']])
stair=unary_union([Polygon(c['polygon']) for c in inp['cores'] if c['type']=='staircase'])

bands=[]
for w in L['walls']:
    if w['thickness']>0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=1, join_style=1))
bands=unary_union(bands) if bands else Polygon()

free=inner.difference(cores).difference(bands)
rooms=[p for p in getattr(free,'geoms',[free]) if p.area>0.05]

# label assignment
lab=[None]*len(rooms)
problems=[]
for l in L['labels']:
    pt=Point(*l['at'])
    if bands.contains(pt): problems.append(('label in wall',l)); continue
    if not inner.contains(pt): problems.append(('label outside inner',l)); continue
    hit=[k for k,p in enumerate(rooms) if p.contains(pt)]
    if len(hit)!=1: problems.append(('label hits %d rooms'%len(hit),l)); continue
    k=hit[0]
    if lab[k] is not None: problems.append(('double label',l))
    lab[k]=(l.get('unit'), l['type'])

# nets
nets={}
for k,p in enumerate(rooms):
    if lab[k] and lab[k][0] is not None and lab[k][1]!='balcony':
        nets[lab[k][0]]=nets.get(lab[k][0],0)+p.area
print('WORLD NETS', {k:round(v,2) for k,v in sorted(nets.items())})
print('targets', {p['unit_index']:p['net_area'] for p in inp['programme']})

# room counts
for u in range(inp['units']):
    cnt=sum(1 for k in range(len(rooms)) if lab[k] and lab[k][0]==u and lab[k][1] in ('living','bedroom'))
    kit=sum(1 for k in range(len(rooms)) if lab[k] and lab[k][0]==u and lab[k][1]=='kitchen')
    print('unit',u,'rooms=',cnt+0.5*kit,'expected',inp['programme'][u]['rooms'])

# door graph
def neighbors(pt):
    bd=1e9; best=None
    for w in L['walls']:
        if w['thickness']<=0: continue
        cs=w['path']
        for a,b in zip(cs[:-1],cs[1:]):
            d=LineString([a,b]).distance(pt)
            if d<bd: bd=d; best=(a,b,w['thickness'])
    if best is None or bd>0.15: return None
    a,b,t=best
    dx,dy=b[0]-a[0],b[1]-a[1]; Ln=math.hypot(dx,dy)
    if Ln<1e-9: return None
    nx,ny=-dy/Ln,dx/Ln
    res=[]
    for sgn in (1,-1):
        q=Point(pt.x+nx*sgn*(t/2+0.07), pt.y+ny*sgn*(t/2+0.07))
        if cores.contains(q): res.append('CORE'); continue
        for k,p in enumerate(rooms):
            if p.contains(q): res.append(k); break
    return res

adj={k:set() for k in range(len(rooms))}
core_links=[]
for d in L['doors']:
    nb=neighbors(Point(*d['at']))
    if nb is None or len(nb)<2:
        problems.append(('door bad',d,nb)); continue
    a,b=nb[:2]
    if a=='CORE' or b=='CORE':
        core_links.append((d['kind'], a if a!='CORE' else b)); continue
    adj[a].add(b); adj[b].add(a)

def comp(s):
    seen={s}; q=deque([s])
    while q:
        u=q.popleft()
        for v in adj[u]:
            if v not in seen: seen.add(v); q.append(v)
    return seen

corr=[k for k in range(len(rooms)) if lab[k]==(None,'corridor')]
print('corridor rooms',corr)
for u in range(inp['units']):
    idx=[k for k in range(len(rooms)) if lab[k] and lab[k][0]==u and lab[k][1]!='balcony']
    c=comp(idx[0])
    miss=[lab[k] for k in idx if k not in c]
    print('unit',u,'disconnected',miss)
# entrance connectivity to corridor
for d in L['doors']:
    if d['kind']!='entrance': continue
    nb=neighbors(Point(*d['at']))
    ls=[lab[k] if k!='CORE' else 'CORE' for k in nb] if nb else []
    print('entrance',d['at'],ls)
print('core links (corridor->stair):',core_links)
# corridor connected to stair?
print('corridor touches stair:', any(stair.boundary.distance(rooms[k])<0.12 for k in corr))

# geometry sanity
print('wall bands outside outline area:', round(bands.difference(outline).area,3))
print('wall-core overlap:', round(bands.intersection(cores).area,3))
print('unused floor area:', round(free.area - sum(p.area for k,p in enumerate(rooms) if lab[k]),2))
print('PROBLEMS:')
for p in problems: print('  ',p)
