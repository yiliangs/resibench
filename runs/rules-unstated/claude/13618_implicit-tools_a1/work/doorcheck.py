from design import *
import numpy as np
rooms=build(walls,labels,doors,show=False,plot='p.png')
def name(pt):
    for lab,f in rooms:
        if f.buffer(0.02).contains(pt): return f"{lab['type']}{lab.get('unit','P')}"
    for c in cpolys:
        if c.buffer(0.02).contains(pt): return 'CORE'
    return '?'
for d in doors:
    p=np.array(d['at']); best=None
    for path,t in walls:
        for a,b in zip(path[:-1],path[1:]):
            a=np.array(a);b=np.array(b); ab=b-a; L2=ab@ab
            s=np.clip((p-a)@ab/L2,0,1); dist=np.linalg.norm(a+s*ab-p)
            if best is None or dist<best[0]: best=(dist,a,b,t)
    dist,a,b,t=best; ab=(b-a)/np.linalg.norm(b-a); n=np.array([-ab[1],ab[0]])
    off=max(t,0.05)/2+0.08
    s1=name(Point(p+n*off)); s2=name(Point(p-n*off))
    # door extent within walls of same faces
    e1=name(Point(p+ab*d['width']/2+n*off)); e2=name(Point(p-ab*d['width']/2+n*off))
    e3=name(Point(p+ab*d['width']/2-n*off)); e4=name(Point(p-ab*d['width']/2-n*off))
    flag='' if (e1==e2==s1 and e3==e4==s2) else '  <-- EDGE PROBLEM'
    print(d['kind'],np.round(p,2),s1,'|',s2,flag)
