import sys, json
sys.path.insert(0,'/home/agent/work/scripts')
exec(open('/home/agent/work/scripts/evalr.py').read().split('# doors:')[0].replace("print(","(lambda *a,**k:None)("))
cpu=unary_union(cores)
def spaceat(pt):
    for j,g in enumerate(polys):
        if g.contains(pt): return (spaces[j]['type'],spaces[j].get('unit')) if j in spaces else 'UNL'
    for k,cp in zip(D['cores'],cores):
        if cp.contains(pt): return k['type']
    return 'WALL'
for d in J['doors']:
    pt=Point(d['at']); best=None
    for wl in J['walls']:
        if wl['thickness']==0: continue
        ls=LineString(wl['path']); dd=ls.distance(pt)
        if dd<0.02 and (best is None or dd<best[0]): best=(dd,wl)
    if not best: print('NO WALL',d); continue
    wl=best[1]; ls=LineString(wl['path']); s=ls.project(pt)
    # local direction
    p1=ls.interpolate(max(s-0.01,0)); p2=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    nx,ny=-dy,dx; t=wl['thickness']; res=set()
    for f in [-0.5,-0.25,0,0.25,0.5]:
        cx,cy=pt.x+dx*f*d['width'],pt.y+dy*f*d['width']
        a_=spaceat(Point(cx+nx*(t/2+0.04),cy+ny*(t/2+0.04))); b_=spaceat(Point(cx-nx*(t/2+0.04),cy-ny*(t/2+0.04)))
        res.add((str(a_),str(b_)))
    ok=len(res)==1
    print('OK ' if ok else 'BAD',d['kind'],d['width'],[tuple(round(x,2) for x in toL(d['at']))],res)
