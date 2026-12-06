import sys, math, json, pickle
sys.path.insert(0, '/home/agent/work/dev')
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, transform as sh_transform
from geom import outline, cores, DATA
import design2 as d2
import design3 as d3
roomfaces=d3.roomfaces; pubcorr=d3.pubcorr; terrpoly=d3.terrpoly
FAC=d2.FAC
# corridor faces
corrfaces=[f for (n,u),fs in d2.groups.items() if n=='corridor' for f in fs]
# all labeled faces: (poly, type, unit)
allf=[]
for (u,t,f) in roomfaces: allf.append((f,t,u))
for f in corrfaces: allf.append((f,'corridor',None))
# labels
labels=[]
for (f,t,u) in allf:
    p=f.representative_point()
    lb={'at':[round(p.x,2),round(p.y,2)],'type':t}
    if u is not None: lb['unit']=u
    labels.append(lb)
# walls: unique edges of all face boundaries, skip outline edges
def edges(poly):
    cs=list(poly.exterior.coords)
    return [(a,b) for a,b in zip(cs,cs[1:])]
def on_outline(a,b):
    m=Point(((a[0]+b[0])/2,(a[1]+b[1])/2))
    return outline.boundary.distance(m)<0.06
seen=set(); walls=[]
for (f,t,u) in allf:
    for a,b in edges(f):
        ka=(round(a[0],2),round(a[1],2)); kb=(round(b[0],2),round(b[1],2))
        key=tuple(sorted((ka,kb)))
        if key in seen: continue
        seen.add(key)
        if on_outline(a,b): continue
        if math.hypot(b[0]-a[0],b[1]-a[1])<0.05: continue
        walls.append({'path':[list(ka),list(kb)],'thickness':0.15})
# doors: adjacency between faces
def shared_edge(f1,f2):
    b=f1.boundary.intersection(f2.boundary)
    if b.is_empty: return None
    if b.length<0.7: return None
    # get a midpoint along shared boundary
    if hasattr(b,'geoms'):
        seg=max(b.geoms,key=lambda g:g.length)
    else: seg=b
    if seg.length<0.7: return None
    p=seg.interpolate(0.5,normalized=True)
    return (p.x,p.y),seg.length
doors=[]
# entrance: each unit face touching pubcorr
for u in terrpoly:
    best=None;bl=0
    for (f,t,uu) in allf:
        if uu!=u: continue
        for cf in corrfaces:
            se=shared_edge(f,cf)
            if se and se[1]>bl: bl=se[1];best=se[0]
    if best: doors.append({'at':[round(best[0],2),round(best[1],2)],'width':1.0,'kind':'entrance'})
# room doors: connect corridor/living to other rooms within unit
for u in terrpoly:
    uf=[(f,t) for (f,t,uu) in allf if uu==u]
    for i,(f1,t1) in enumerate(uf):
        for (f2,t2) in uf[i+1:]:
            if t1==t2: continue
            pair={t1,t2}
            connect=False
            if 'corridor' in pair: connect=True
            if pair=={'living','kitchen'}: connect=True
            if pair=={'bedroom','bathroom'}: connect=True
            if not connect: continue
            se=shared_edge(f1,f2)
            if se:
                w=1.4 if pair=={'living','kitchen'} else 0.85
                doors.append({'at':[round(se[0][0],2),round(se[0][1],2)],'width':w,'kind':'room'})
out={'facade':FAC,'walls':walls,'labels':labels,'doors':doors}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=0)
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
print('entrances',sum(1 for d in doors if d['kind']=='entrance'))
