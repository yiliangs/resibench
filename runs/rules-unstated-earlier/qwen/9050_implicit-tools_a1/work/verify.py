import json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union

D=json.load(open('/home/agent/work/input.json'))
O=json.load(open('/home/agent/work/layout.json'))
F=O['facade']
outline=Polygon(D['outline'])
usable=outline.buffer(-F)
facade_band=outline.difference(usable)
cores=[]
for c in D['cores']:
    p=c['polygon']
    cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
core_solid=unary_union(cores)
wb=[]
for w in O['walls']:
    if w['thickness']>0:
        wb.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
walls_u=unary_union(wb) if wb else Polygon()
# core clearance
intr=walls_u.intersection(core_solid).area
print('wall intrusion into cores:', round(intr,4))
free=usable.difference(unary_union([walls_u,core_solid]))
rs=[p for p in (free.geoms if isinstance(free,MultiPolygon) else [free]) if p.area>0.02]
# labels
def room_at(pt):
    for i,p in enumerate(rs):
        if p.contains(pt): return i
    return None
lab_rooms={}
net={}
counts={}
for l in O['labels']:
    pt=Point(l['at'])
    if walls_u.contains(pt) or facade_band.contains(pt) or core_solid.contains(pt):
        print('LABEL IN WALL/CORE', l); continue
    r=room_at(pt)
    if r is None: print('LABEL NO ROOM', l); continue
    if r in lab_rooms: print('DUP LABEL room', r, l)
    lab_rooms[r]=l
    u=l.get('unit')
    if u is not None and l['type']!='balcony':
        net[u]=net.get(u,0)+rs[r].area
    if u is not None:
        counts.setdefault(u,{}).setdefault(l['type'],0)
        counts[u][l['type']]+=1
print('NET', {k:round(v,2) for k,v in sorted(net.items())})
print('targets', {p['unit_index']:p['net_area'] for p in D['programme']})
for u in sorted(counts): print('unit',u,counts[u])
# doors on walls + connectivity
adj={i:set() for i in range(len(rs))}
for d in O['doors']:
    pt=Point(d['at'])
    best=None; bd=1e9
    for w in O['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path']); dd=ls.distance(pt)
        if dd<bd: bd=dd; best=w
    if bd>0.06: print('DOOR not on wall', d)
    found=set()
    if best:
        ls=LineString(best['path'])
        # local direction via nearest segment
        import math
        coords=list(ls.coords)
        ni=ls.interpolate(ls.project(pt))
        # find segment
        for i in range(len(coords)-1):
            seg=LineString([coords[i],coords[i+1]])
            if seg.distance(pt)<0.06:
                dx=coords[i+1][0]-coords[i][0]; dy=coords[i+1][1]-coords[i][1]
                ln=math.hypot(dx,dy); nx,ny=-dy/ln,dx/ln
                for s in (0.3,-0.3):
                    r=room_at(Point(d['at'][0]+nx*s,d['at'][1]+ny*s))
                    if r is not None: found.add(r)
                break
    found=list(found)
    for i in range(len(found)):
        for j in range(i+1,len(found)):
            adj[found[i]].add(found[j]); adj[found[j]].add(found[i])
corr=[r for r,l in lab_rooms.items() if l['type']=='corridor' and 'unit' not in l]
seen=set(corr); stack=list(corr)
while stack:
    n=stack.pop()
    for m in adj[n]:
        if m not in seen: seen.add(m); stack.append(m)
bad=[(round(rs[r].area,2),lab_rooms.get(r)) for r in range(len(rs)) if r not in seen and r in lab_rooms]
print('labeled unreachable:', bad)
print('rooms', len(rs), 'labeled', len(lab_rooms))
