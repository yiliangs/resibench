import sys,json; sys.path.insert(0,'/home/agent/work/tools')
from evalr import *
from shapely.geometry import LineString,Point
G=json.load(open('/home/agent/work/layout.json'))
polys,res=evaluate(G,'/home/agent/work/global.png',local=False)
# wall-core overlap
C=unary_union([p for t,p in cores])
for w in G['walls']:
    if w['thickness']>0:
        b=LineString([rot(p) for p in w['path']]).buffer(w['thickness']/2,cap_style=2,join_style=2)
        o=b.intersection(C).area
        if o>0.005: print('wall overlaps core',round(o,3),w)
def space_at(pt):
    for i,p in enumerate(polys):
        if p.distance(pt)<0.02 and i in res: 
            return i
    return None
for d in G['doors']:
    P=rot(d['at']); best=None
    for w in G['walls']:
        pts=[rot(p) for p in w['path']]
        for a,b in zip(pts,pts[1:]):
            ls=LineString([a,b]); dist=ls.distance(Point(P))
            if dist<0.03 and (best is None or dist<best[0]): best=(dist,a,b,w['thickness'])
    if not best: print('door not in wall',d); continue
    _,a,b,t=best
    import math
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); ux,uy=dx/n,dy/n; nx,ny=-uy,ux
    sides=[]
    for s in (-1,1):
        ids=set()
        for k in (-0.45,0,0.45):
            q=Point(P[0]+ux*k*d['width']+s*nx*(t/2+0.03),P[1]+uy*k*d['width']+s*ny*(t/2+0.03))
            hit=[i for i,p in enumerate(polys) if p.contains(q)]
            ids.add(hit[0] if hit else None)
        sides.append(ids)
    def nm(ids): return [ (res[i]['type'],res[i].get('unit','P')) if i in res else ('CORE/VOID' if i is None else 'unl') for i in ids]
    ok=all(len(s)==1 and None not in s for s in sides)
    print('OK ' if ok else 'BAD', d['kind'],d['width'],nm(sides[0]),nm(sides[1]))
cor=[polys[i] for i,l in res.items() if l['type']=='corridor' and 'unit' not in l][0]
el=[p for t,p in cores if t=='elevator'][0]; st=[p for t,p in cores if t=='staircase'][0]
print('corr-elev touch', round(cor.intersection(el.buffer(0.02)).area,3), 'corr-stair dist',round(cor.distance(st),3))
cov=1-sum(p.area for i,p in enumerate(polys) if i not in res)/outline.area; print('coverage',cov)
