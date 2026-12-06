import sys,json,math; sys.path.insert(0,'/home/agent/work/tools')
from geo import *
L=json.load(open('/home/agent/work/layout.json'))
parts,res=build(L)
name={id(p):f"{lab['type']}{lab.get('unit','')}@{lab['at']}" for lab,p in res if p}
for dr in L['doors']:
    P=Point(dr['at'])
    # find wall
    best=None
    for w in L['walls']:
        ls=LineString(w['path']); dd=ls.distance(P)
        if w['thickness']>0 and (best is None or dd<best[0]): best=(dd,w,ls)
    dd,w,ls=best
    s=ls.project(P); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=w['thickness']/2+0.05; out=[]
    for sg in (1,-1):
        for t in (-dr['width']/2+0.05,0,dr['width']/2-0.05):
            q=Point(P.x+sg*nx*off+dx/n*t,P.y+sg*ny*off+dy/n*t)
            hit=[name.get(id(p),'unlab') for p in parts if p.contains(q)]
            out.append(hit[0] if hit else '-')
    print(dr['kind'],round(dd,3),out)
