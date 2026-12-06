import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(inp['outline'])
cores = [Polygon(c['polygon']) for c in inp['cores']]
fac = lay['facade']
interior = outline.buffer(-fac)
bands = unary_union([LineString(w['path']).buffer(w['thickness']/2 if w['thickness']>0 else 0.004, cap_style=2) for w in lay['walls']])
free = interior.difference(bands)
for c in cores: free = free.difference(c)
polys = [g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>0.05]

labels = lay['labels']
spaces=[]
for g in polys:
    lab=None
    for L in labels:
        if g.contains(Point(L['at'])): lab=L; break
    spaces.append((g,lab))
unit_net={0:0,1:0,2:0}; unlabeled=[]
for g,lab in spaces:
    if lab is None: unlabeled.append(round(g.area,2)); continue
    if 'unit' in lab: unit_net[lab['unit']]+=g.area
print('spaces',len(spaces),'unlabeled',unlabeled)
print('nets',{k:round(v,2) for k,v in unit_net.items()},'targets 37/65/56')
for g,lab in spaces:
    if lab: print(lab['type'],lab.get('unit'),round(g.area,2))

# core separation: unit spaces must not touch cores
mind=99
for g,lab in spaces:
    if lab and 'unit' in lab:
        for c in cores:
            mind=min(mind,g.distance(c))
print('min unit-core distance',round(mind,3))

# door adjacency graph
def space_at(pt):
    for i,(g,lab) in enumerate(spaces):
        if g.contains(Point(pt)): return i
    return None
adj={i:set() for i in range(len(spaces))}
doorinfo=[]
for d in lay['doors']:
    p=Point(d['at'])
    # nearest wall
    best=None;bd=1e9
    for w in lay['walls']:
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<bd: bd=dd;best=w
    ls=LineString(best['path'])
    # direction via projection
    t=ls.project(p); pa=ls.interpolate(max(0,t-0.1)); pb=ls.interpolate(min(ls.length,t+0.1))
    dx,dy=pb.x-pa.x,pb.y-pa.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=best['thickness']/2+0.06
    s1=space_at((p.x+nx*off,p.y+ny*off)); s2=space_at((p.x-nx*off,p.y-ny*off))
    doorinfo.append((d['kind'],s1,s2))
    if s1 is not None and s2 is not None:
        adj[s1].add(s2); adj[s2].add(s1)
# public corridor index
pub=[i for i,(g,lab) in enumerate(spaces) if lab and lab['type']=='corridor' and 'unit' not in lab]
print('public spaces',pub)
# open-plan (zero thickness) connections
for w in lay['walls']:
    if w['thickness']==0:
        ls=LineString(w['path'])
        for t in [ls.length*f for f in (0.25,0.5,0.75)]:
            p=ls.interpolate(t); pa=ls.interpolate(max(0,t-0.1)); pb=ls.interpolate(min(ls.length,t+0.1))
            dx,dy=pb.x-pa.x,pb.y-pa.y; n=math.hypot(dx,dy) or 1; nx,ny=-dy/n,dx/n
            s1=space_at((p.x+nx*0.06,p.y+ny*0.06)); s2=space_at((p.x-nx*0.06,p.y-ny*0.06))
            if s1 is not None and s2 is not None: adj[s1].add(s2); adj[s2].add(s1)
# BFS from public
seen=set(pub); stack=list(pub)
while stack:
    x=stack.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); stack.append(y)
unreach=[(spaces[i][1]['type'],spaces[i][1].get('unit')) for i in range(len(spaces)) if i not in seen and spaces[i][1]]
print('unreachable spaces',unreach)
# entrance doors must connect public to a unit
for k,s1,s2 in doorinfo:
    if k=='entrance':
        labs=[spaces[s][1] if s is not None else None for s in (s1,s2)]
        ok=any(l and 'unit' not in l and l['type']=='corridor' for l in labs) and any(l and 'unit' in l for l in labs)
        if not ok: print('BAD entrance',labs)
print('doors',len(lay['doors']))
for d,(k,s1,s2) in zip(lay['doors'],doorinfo):
    l1=spaces[s1][1] if s1 is not None else None
    l2=spaces[s2][1] if s2 is not None else None
    print(d['kind'],d['at'],(l1['type'],l1.get('unit')) if l1 else None,(l2['type'],l2.get('unit')) if l2 else None)
# label clear of walls
for L in labels:
    p=Point(L['at'])
    if bands.contains(p) or not interior.contains(p): print('LABEL IN WALL',L)
    for c in cores:
        if c.contains(p): print('LABEL IN CORE',L)
print('done')
