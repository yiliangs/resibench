import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import design as D
import layout_engine as E
import geom

def assign_labels(polys):
    lab = [None]*len(polys)
    for s in E.SPACES:
        c = s['poly'].representative_point()
        for k,p in enumerate(polys):
            if p.contains(c):
                lab[k] = (s['unit'], s['type']); break
    return lab

def door_neighbors(walls, polys, pt):
    # find nearest wall segment
    best=None; bd=1e9
    for w in walls:
        if w['thickness']<=0: continue
        cs=w['path']
        for a,b in zip(cs[:-1],cs[1:]):
            ls=LineString([a,b]); d=ls.distance(Point(*pt))
            if d<bd: bd=d; best=(a,b,w['thickness'])
    if best is None or bd>0.12: return None
    a,b,t=best
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
    nx,ny=-dy/L,dx/L
    res=[]
    for sgn in (1,-1):
        q=Point(pt[0]+nx*sgn*(t/2+0.06), pt[1]+ny*sgn*(t/2+0.06))
        for k,p in enumerate(polys):
            if p.contains(q): res.append(k); break
    return res

def check():
    walls=E.build_walls(); polys=E.compute_rooms(walls); lab=assign_labels(polys)
    print('unlabeled polys:', [round(polys[k].area,2) for k in range(len(polys)) if lab[k] is None and polys[k].area>0.3])
    # graph
    n=len(polys); adj={i:set() for i in range(n)}
    door_info=[]
    for (x,y,wd,kind) in D.DOORS:
        nb=door_neighbors(walls,polys,(x,y))
        if nb is None or len(nb)<2:
            door_info.append((x,y,kind,'BAD',nb)); continue
        a,b=nb[:2]
        adj[a].add(b); adj[b].add(a)
        door_info.append((x,y,kind,(lab[a],lab[b]),None))
    for di in door_info:
        if di[3]=='BAD': print('BAD DOOR',di)
    # connectivity per unit
    from collections import deque
    def comp(start):
        seen={start}; q=deque([start])
        while q:
            u=q.popleft()
            for v in adj[u]:
                if v not in seen: seen.add(v); q.append(v)
        return seen
    corridor_idx=[k for k in range(n) if lab[k]==(None,'corridor')]
    print('corridor polys:',corridor_idx)
    for u in range(4):
        idxs=[k for k in range(n) if lab[k] and lab[k][0]==u and lab[k][1]!='balcony']
        if not idxs: continue
        c=comp(idxs[0])
        missing=[k for k in idxs if k not in c]
        ent=[di for di in door_info if di[3]!='BAD' and any(lab[k] and lab[k][0]==u for k in [])]
        print('unit',u,'rooms',len(idxs),'disconnected:',[lab[k] for k in missing])
    # entrance doors connect unit to corridor
    for (x,y,wd,kind) in D.DOORS:
        if kind!='entrance': continue
        nb=door_neighbors(walls,polys,(x,y))
        labs=[lab[k] for k in nb] if nb else []
        print('entrance',x,y,'->',labs)
    return walls,polys,lab

if __name__=='__main__':
    check()
