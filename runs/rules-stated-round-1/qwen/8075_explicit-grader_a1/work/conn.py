import build as b
from shapely.geometry import Point, LineString
import math
# map point->room index
def room_at(pt):
    for i,(p,f) in enumerate(b.rooms):
        if p.contains(Point(pt)): return i
    return None
# door adjacency
adj={i:set() for i in range(len(b.rooms))}
for pt,w,k in b.DR:
    # find wall direction
    ang=None
    for path,t in b.W:
        if t<=0: continue
        ls=LineString(path)
        if ls.distance(Point(pt))<t/2+0.06:
            pr=ls.project(Point(pt))
            p1=ls.interpolate(max(0,pr-0.05)); p2=ls.interpolate(min(ls.length,pr+0.05))
            ang=math.atan2(p2.y-p1.y,p2.x-p1.x); break
    if ang is None:
        print('DOOR NOT ON WALL',pt); continue
    nx,ny=-math.sin(ang),math.cos(ang)
    a=room_at((pt[0]+nx*0.25,pt[1]+ny*0.25)); c=room_at((pt[0]-nx*0.25,pt[1]-ny*0.25))
    if a is None or c is None:
        print('door side missing',pt,a,c); continue
    adj[a].add(c); adj[c].add(a)
    fa=b.rooms[a][1]; fc=b.rooms[c][1]
    if k=='entrance':
        print('ENTRANCE',pt,'->',fa,fc)
# connectivity per unit
for uu in (0,1,2):
    idx=[i for i,(p,f) in enumerate(b.rooms) if f and f[1]==uu]
    seen=set(); stack=[idx[0]]
    while stack:
        x=stack.pop()
        if x in seen: continue
        seen.add(x)
        for y in adj[x]:
            if y in idx and y not in seen: stack.append(y)
    missing=[i for i in idx if i not in seen]
    print('unit',uu,'rooms',len(idx),'connected',len(seen),'MISSING',[b.rooms[i][1] for i in missing])
# public corridor connected to stair door
pub=[i for i,(p,f) in enumerate(b.rooms) if f and f[0]=='corridor' and f[1] is None]
print('public corridor comps',len(pub))
# demising: check different-unit rooms not adjacent without wall (share boundary)
for i in range(len(b.rooms)):
    for j in range(i+1,len(b.rooms)):
        fi=b.rooms[i][1]; fj=b.rooms[j][1]
        if fi and fj and fi[1] is not None and fj[1] is not None and fi[1]!=fj[1]:
            shared=b.rooms[i][0].boundary.intersection(b.rooms[j][0].boundary).length
            if shared>0.05:
                print('UNITS TOUCH',fi,fj,'shared %.2f'%shared)
print('done')
