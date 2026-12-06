import json,sys
exec(open('ev0.py').read().split("if __name__")[0])
L=json.load(open(sys.argv[1]))
inner,W,C,geoms,rooms=build(L)
def roomat(pt):
    for i,(lab,g) in enumerate(rooms):
        if g is not None and g.buffer(0.01).contains(Point(pt)): return i
    return None
def wall_dir(pt):
    best=None
    for w in L['walls']:
        ls=LineString(w['path']); d=ls.distance(Point(pt))
        if best is None or d<best[0]:
            # direction of nearest segment
            p=w['path']; segs=[(p[i],p[i+1]) for i in range(len(p)-1)]
            s=min(segs,key=lambda s:LineString(s).distance(Point(pt)))
            best=(d,s,w['thickness'])
    return best
adj={i:set() for i in range(len(rooms))}
for d in L['doors']:
    dist,s,t=wall_dir(d['at'])
    (x0,y0),(x1,y1)=s; import math
    l=math.hypot(x1-x0,y1-y0); nx_,ny_=-(y1-y0)/l,(x1-x0)/l; tx,ty=(x1-x0)/l,(y1-y0)/l
    off=t/2+0.06
    res=[]
    for sgn in (1,-1):
        ids=set()
        for a in (-d['width']/2+0.05,0,d['width']/2-0.05):
            ids.add(roomat((d['at'][0]+sgn*off*nx_+a*tx,d['at'][1]+sgn*off*ny_+a*ty)))
        res.append(ids)
    ok=all(len(r)==1 and None not in r for r in res)
    a,b=list(res[0])[0],list(res[1])[0]
    if not ok or dist>0.02: print('DOOR PROBLEM',d,dist,res)
    else:
        adj[a].add(b); adj[b].add(a)
        la,lb=rooms[a][0],rooms[b][0]
        if d['kind']=='entrance' and not ((la.get('unit') is None)!=(lb.get('unit') is None)): print('bad entrance',d)
        if d['kind']=='room' and la.get('unit')!=lb.get('unit'): print('room door across units',d)
for i,(la,ga) in enumerate(rooms):
    for j,(lb,gb) in enumerate(rooms):
        if i<j and ga is not None and gb is not None and la.get('unit')==lb.get('unit'):
            if ga.boundary.intersection(gb.boundary).length>0.6: adj[i].add(j); adj[j].add(i)
# connectivity
pub=[i for i,(l,g) in enumerate(rooms) if l.get('unit') is None]
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
for i,(lab,g) in enumerate(rooms):
    if i not in seen: print('UNREACHABLE',lab)
# windows
fac=OUT.exterior.buffer(L['facade']+0.05)
for lab,g in rooms:
    if lab['type'] in('living','bedroom','kitchen'):
        ln=g.exterior.intersection(fac).length if g else 0
        if ln<1.0: print('no facade',lab,round(ln,2))
# walls on core
for w in L['walls']:
    if w['thickness']>0:
        b=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
        if b.intersection(C).area>1e-4: print('wall overlaps core',w,b.intersection(C).area)
# rooms touching cores
for lab,g in rooms:
    if g is not None and g.distance(C)<0.005 and lab.get('unit') is not None: print('room touches core',lab)
print('checked')
