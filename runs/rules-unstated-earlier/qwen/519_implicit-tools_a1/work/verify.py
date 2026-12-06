import json, math
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import check
from check import to_uv, OUT, CORES

lay=json.load(open('/home/agent/work/layout.json'))
fac=lay['facade']
band=OUT.difference(OUT.buffer(-fac))
wp=[]
for w in lay['walls']:
    if w['thickness']>0:
        wp.append(LineString([to_uv(p) for p in w['path']]).buffer(w['thickness']/2,cap_style=2,join_style=2))
solids=unary_union([band]+wp+CORES)
free=OUT.difference(solids)
faces=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
# zero walls cut
zero=[LineString([to_uv(p) for p in w['path']]) for w in lay['walls'] if w['thickness']<=0]
from shapely.ops import split
nf=[]
for g in faces:
    pieces=[g]
    for zl in zero:
        nxt=[]
        for pc in pieces:
            if pc.intersects(zl):
                try: nxt.extend([x for x in split(pc,zl).geoms if x.area>0.05])
                except Exception: nxt.append(pc)
            else: nxt.append(pc)
        pieces=nxt
    nf.extend(pieces)
faces=nf

def face_of(pt):
    for i,f in enumerate(faces):
        if f.contains(pt): return i
    return None

# label -> face
labface={}
for lb in lay['labels']:
    labface[face_of(Point(to_uv(lb['at'])))]=lb

# door adjacency
edges=[]
door_info=[]
for dr in lay['doors']:
    p=Point(to_uv(dr['at']))
    disk=p.buffer(0.5)
    inter=disk.intersection(free if False else unary_union(faces))
    polys=[g for g in (inter.geoms if inter.geom_type=='MultiPolygon' else [inter]) if g.area>0.02]
    fs=set()
    for g in polys:
        fi=face_of(g.representative_point())
        if fi is not None: fs.add(fi)
    cores=set()
    for ci,c in enumerate(CORES):
        if disk.intersects(c): cores.add(ci)
    door_info.append((dr,fs,cores))
    nodes=['F%d'%f for f in fs]+['C%d'%c for c in cores]
    for a in nodes:
        for b in nodes:
            if a<b: edges.append((a,b))

# open-plan zero walls connect the two faces they separate
for zl in zero:
    mp=zl.interpolate(0.5,normalized=True)
    import math as _m
    dx,dy=zl.coords[-1][0]-zl.coords[0][0], zl.coords[-1][1]-zl.coords[0][1]
    ln=_m.hypot(dx,dy); nx,ny=-dy/ln,dx/ln
    a=face_of(Point(mp.x+nx*0.06,mp.y+ny*0.06)); b=face_of(Point(mp.x-nx*0.06,mp.y-ny*0.06))
    if a is not None and b is not None and a!=b: edges.append(('F%d'%a,'F%d'%b))

# graph
from collections import defaultdict, deque
adj=defaultdict(set)
for a,b in edges: adj[a].add(b); adj[b].add(a)
def comp(start):
    seen={start}; q=deque([start])
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y not in seen: seen.add(y); q.append(y)
    return seen

print("=== DOORS ===")
for dr,fs,cores in door_info:
    names=[]
    for fi in fs:
        lb=labface.get(fi)
        names.append(f"{lb['type']}{('/u'+str(lb['unit'])) if lb and 'unit' in lb else ('/pub' if lb else '/?')}" if lb else f"face{fi}?")
    cn=['stair' if CORES[c].area>5 else ('elev' if CORES[c].area>1 else 'shaft') for c in cores]
    print(dr['kind'], [round(x,2) for x in dr['at']], '->', names, cn)

print("=== UNIT CONNECTIVITY ===")
for u in range(4):
    ufaces=['F%d'%fi for fi,lb in labface.items() if lb and lb.get('unit')==u and lb['type']!='balcony']
    # entrance edges
    ok=False
    for dr,fs,cores in door_info:
        if dr['kind']=='entrance' and ({'F%d'%f for f in fs} & set(ufaces)):
            other=({'F%d'%f for f in fs}-set(ufaces))|{'C%d'%c for c in cores}
            # other should be public corridor or stair
            for o in other:
                if o.startswith('F'):
                    lb=labface.get(int(o[1:]))
                    if lb and lb['type']=='corridor' and 'unit' not in lb: ok=True
                elif o.startswith('C'):
                    ci=int(o[1:]);
                    if CORES[ci].area>5: ok=True
    # all rooms connected via room doors within unit (+ entrance)
    base=ufaces[0]
    c=comp(base)
    missing=[labface[int(fi[1:])]['type'] for fi in ufaces if fi not in c]
    print(f"unit {u}: entrance_ok={ok} rooms_connected={'YES' if not missing else 'NO missing '+str(missing)}")

print("=== PUBLIC CIRCULATION ===")
pub=['F%d'%fi for fi,lb in labface.items() if lb and lb['type']=='corridor' and 'unit' not in lb]
c=comp(pub[0])
print('corridor touches stair:', any(isinstance(x,str) and x.startswith('C') and CORES[int(x[1:])].area>5 for x in c))
print('corridor touches elevator:', any(isinstance(x,str) and x.startswith('C') and 1<CORES[int(x[1:])].area<5 for x in c))
