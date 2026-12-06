import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict, deque

D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
def poly(p):
    if isinstance(p,dict): return Polygon(p['exterior'],p.get('holes',[]))
    return Polygon(p)
O=poly(D['outline']); cores=[poly(c['polygon']) for c in D['cores']]
core_types=[c['type'] for c in D['cores']]
FAC=L['facade']; inner=O.buffer(-FAC,join_style=2)
bands=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
barriers=unary_union(bands+[O.difference(inner)]+cores)
free=O.difference(barriers)
faces=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.02]
def face_at(pt):
    for i,f in enumerate(faces):
        if f.contains(pt): return i
    return None
def core_at(pt):
    for i,c in enumerate(cores):
        if c.contains(pt): return i
    return None
# label faces
face_unit={}; face_type={}
for l in L['labels']:
    fi=face_at(Point(l['at']))
    if fi is not None:
        face_unit[fi]=l.get('unit'); face_type[fi]=l['type']
# doors: find adjacent faces by sampling across the door
# determine door orientation from nearest wall
def door_sides(d):
    pt=Point(d['at']); w=d['width']
    # find wall containing pt
    best=None
    for wl in L['walls']:
        ls=LineString(wl['path'])
        if ls.distance(pt)<0.06:
            best=wl; break
    if best is None: return None
    cs=best['path']; dx=cs[-1][0]-cs[0][0]; dy=cs[-1][1]-cs[0][1]; Ln=math.hypot(dx,dy)
    nx,ny=-dy/Ln,dx/Ln  # normal
    off=0.2
    p1=Point(d['at'][0]+nx*off,d['at'][1]+ny*off)
    p2=Point(d['at'][0]-nx*off,d['at'][1]-ny*off)
    def side(p):
        f=face_at(p)
        if f is not None: return ('face',f)
        c=core_at(p)
        if c is not None: return ('core',c)
        if not O.contains(p): return ('outside',None)
        return ('barrier',None)
    return side(p1),side(p2)
graph=defaultdict(set)
entrances=defaultdict(list)
bad_doors=[]
for idx,d in enumerate(L['doors']):
    s=door_sides(d)
    if s is None: bad_doors.append((idx,'not on wall')); continue
    a,b=s
    if a[0]=='barrier' or b[0]=='barrier':
        bad_doors.append((idx,'side in barrier',a,b)); continue
    if a==b: bad_doors.append((idx,'same side',a)); continue
    graph[a].add(b); graph[b].add(a)
    if d['kind']=='entrance':
        # find unit side
        u=None
        for s2 in (a,b):
            if s2[0]=='face' and face_unit.get(s2[1]) is not None: u=face_unit[s2[1]]
        entrances[u].append(idx)
print("bad doors:",bad_doors)
print("entrances per unit:",{u:len(v) for u,v in entrances.items()})
# connectivity per unit: faces of unit connected via graph restricted to unit faces + open
for u in range(7):
    uf=[i for i in range(len(faces)) if face_unit.get(i)==u]
    if not uf: print("unit",u,"NO FACES"); continue
    start=('face',uf[0])
    seen={start}; dq=deque([start])
    while dq:
        x=dq.popleft()
        for y in graph[x]:
            if y[0]=='face' and face_unit.get(y[1])==u and y not in seen:
                seen.add(y); dq.append(y)
    missing=[i for i in uf if ('face',i) not in seen]
    print(f"unit {u}: {len(uf)} faces, connected {len(seen)}, missing {[face_type[i] for i in missing]}")
# escape: unit entrance -> corridor -> staircase core
stair_cores=[i for i,t in enumerate(core_types) if t=='staircase']
print("staircase cores:",stair_cores)
for u in range(7):
    # start from entrance door sides
    reach=set()
    dq=deque()
    for idx in entrances.get(u,[]):
        s=door_sides(L['doors'][idx])
        for sd in s:
            if sd[0]=='core' and sd[1] in stair_cores: reach.add(sd[1])
            if sd[0]=='face' and face_unit.get(sd[1]) is None: dq.append(sd)
    seen=set(dq)
    while dq:
        x=dq.popleft()
        for y in graph[x]:
            if y in seen: continue
            if y[0]=='core' and y[1] in stair_cores: reach.add(y[1])
            if y[0]=='face' and face_unit.get(y[1]) is None: seen.add(y); dq.append(y)
            if y[0]=='core' and core_types[y[1]]=='elevator': seen.add(y); dq.append(y)
    print(f"unit {u} reaches staircases {sorted(reach)}")
