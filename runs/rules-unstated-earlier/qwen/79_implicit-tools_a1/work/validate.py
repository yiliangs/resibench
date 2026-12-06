import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from collections import Counter

inp=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(inp['outline']); FAC=L['facade']
interior=outline.buffer(-FAC)
cores=[Polygon(c['polygon']) for c in inp['cores']]
wp=[]; zl=[]; cl=[]
for w in L['walls']:
    ln=LineString(w['path']).intersection(outline); t=w['thickness']; cl.append((ln,t))
    if t>0: wp.append(ln.buffer(t/2,cap_style=2,join_style=2))
    else: zl.append(ln)
block=unary_union(wp+cores)
pieces=[interior.difference(block)]
for ln in zl:
    nxt=[]
    for p in pieces:
        if p.intersects(ln):
            try: nxt.extend(split(p,ln).geoms)
            except Exception: nxt.append(p)
        else: nxt.append(p)
    pieces=nxt
spaces=[]
for p in pieces:
    if p.area<0.05: continue
    spaces.extend(list(p.geoms) if isinstance(p,MultiPolygon) else [p])
def at(pt):
    q=Point(pt)
    for i,s in enumerate(spaces):
        if s.contains(q): return i
    return None
lab={}
for l in L['labels']:
    i=at(l['at'])
    assert i is not None, ("label in no space",l)
    assert i not in lab, ("two labels one space",l)
    lab[i]=(l['type'],l.get('unit'))
ua={0:0.,1:0.}
for i,s in enumerate(spaces):
    if i in lab and lab[i][1] is not None: ua[lab[i][1]]+=s.area
print("spaces",len(spaces),"labeled",len(lab))
print("NET",{k:round(v,2) for k,v in ua.items()},"target 118/114")
print("unlabeled",[(round(s.area,2)) for i,s in enumerate(spaces) if i not in lab])
for u in (0,1):
    print("unit",u,dict(Counter(t for t,uu in lab.values() if uu==u)))
# doors
adj={i:set() for i in range(len(spaces))}
for d in L['doors']:
    pt=d['at']; q=Point(pt); ow=None
    for k,(ln,t) in enumerate(cl):
        if t>0 and ln.distance(q)<t/2+0.011: ow=k; break
    assert ow is not None, ("door not on wall",d)
    ln=cl[ow][0]; dd=ln.project(q)
    p1=ln.interpolate(max(0,dd-0.05)); p2=ln.interpolate(min(ln.length,dd+0.05))
    dx=p2.x-p1.x; dy=p2.y-p1.y; Ln=math.hypot(dx,dy) or 1
    nx,ny=-dy/Ln,dx/Ln; off=cl[ow][1]/2+0.06
    a=at((pt[0]+nx*off,pt[1]+ny*off)); c=at((pt[0]-nx*off,pt[1]-ny*off))
    if a is not None and c is not None: adj[a].add(c); adj[c].add(a)
for ln in zl:
    t=[i for i,s in enumerate(spaces) if s.distance(ln)<0.2]
    for i in t:
        for j in t:
            if i!=j: adj[i].add(j)
def bfs(s):
    seen={s}; st=[s]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
landing=[i for i,(t,u) in lab.items() if t=='corridor' and u is None]
for u in (0,1):
    rooms=[i for i,(t,uu) in lab.items() if uu==u]
    ent=[i for i in rooms if lab[i][0]=='corridor' and any(l in adj[i] for l in landing)]
    reach=set()
    for e in ent: reach|=bfs(e)
    miss=[lab[i] for i in rooms if i not in reach]
    print("unit",u,"unreachable",miss)
    assert not miss
print("OK")