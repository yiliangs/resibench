import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
import check as C

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
res, parts = C.run(lay,data,verbose=False)
O=Polygon(data['outline'])
core=Polygon(data['cores'][0]['polygon']['exterior'],data['cores'][0]['polygon']['holes'])

# corridor disc test
corr = parts[[r[1] for r in res if r[0]['type']=='corridor' and 'unit' not in r[0]][0]]
er = corr.buffer(-0.6, join_style=2)
print('corridor eroded parts:', [round(g.area,3) for g in (er.geoms if er.geom_type=='MultiPolygon' else [er])])
joined = unary_union([er, core.buffer(-0.05)])
print('eroded corridor+core connected:', joined.geom_type, len(joined.geoms) if joined.geom_type=='MultiPolygon' else 1)
for d in lay['doors']:
    if d['kind']!='entrance': continue
    p=Point(d['at'])
    print('entrance', d['at'], 'dist to eroded corridor', round(er.distance(p),3), 'dist to core', round(core.distance(p),3))

def minrect(poly):
    pts=np.array(poly.convex_hull.exterior.coords)
    best=None
    for i in range(len(pts)-1):
        e=pts[i+1]-pts[i]; n=np.linalg.norm(e)
        if n<1e-9: continue
        u=e/n; v=np.array([-u[1],u[0]])
        pr=np.array([pts@u, pts@v])
        w=pr[0].max()-pr[0].min(); h=pr[1].max()-pr[1].min()
        a=w*h
        if best is None or a<best[0]: best=(a,min(w,h),max(w,h))
    return best

print('--- min rects ---')
for l,i,a,n in res:
    if i is None: continue
    ar,s,lg=minrect(parts[i])
    print(f"{l['type']:9s} u{l.get('unit','-')} area {a:6.2f} short {s:5.2f} long {lg:5.2f} ratio {s/lg:5.3f} fill {a/ar:5.3f}")

# facade edges per room: room edges within 0.32 of outline boundary
ob=O.boundary
print('--- facade length & daylight ---')
for l,i,a,n in res:
    if i is None or l['type'] not in ('living','bedroom'): continue
    p=parts[i]
    fl=0.0
    segs=[]
    cs=list(p.exterior.coords)
    for x,y in zip(cs[:-1],cs[1:]):
        seg=LineString([x,y])
        if ob.distance(seg.interpolate(0.5,normalized=True))<0.34 and ob.distance(seg.interpolate(0.1,normalized=True))<0.34 and ob.distance(seg.interpolate(0.9,normalized=True))<0.34:
            fl+=seg.length; segs.append(seg)
    # daylight sample
    minx,miny,maxx,maxy=p.bounds
    N=90
    xs=np.linspace(minx,maxx,N); ys=np.linspace(miny,maxy,N)
    cell=(maxx-minx)*(maxy-miny)/(N*N)
    good=0; tot=0
    for xx in xs:
        for yy in ys:
            q=Point(xx,yy)
            if not p.contains(q): continue
            tot+=1
            ok=False
            for s in segs:
                t=s.project(q); tp=s.interpolate(t)
                if tp.distance(q)<=6.0 and p.contains(LineString([q,tp]).buffer(0.002)):
                    ok=True; break
            if ok: good+=1
    print(f"{l['type']:9s} u{l.get('unit','-')} facade {fl:5.2f} glaz {fl*1.4:6.2f} need {a/10:5.2f}  daylight {100*good/max(tot,1):5.1f}%")

# living disc parts
print('--- living 1.5m disc parts ---')
for l,i,a,n in res:
    if i is None or l['type']!='living': continue
    p=parts[i]
    e=p.buffer(-0.75,join_style=2)
    if e.is_empty: print('empty'); continue
    cov=unary_union([g.buffer(0.75).intersection(p) for g in (e.geoms if e.geom_type=='MultiPolygon' else [e])])
    gs=[g.area for g in (cov.geoms if cov.geom_type=='MultiPolygon' else [cov])]
    print('u',l.get('unit'),[round(x,2) for x in gs])
