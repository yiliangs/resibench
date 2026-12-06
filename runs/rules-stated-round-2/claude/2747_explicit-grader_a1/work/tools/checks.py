import math
from shapely.geometry import Polygon, MultiPolygon, box
from layout import *
def parts(g): return list(g.geoms) if hasattr(g,'geoms') else ([g] if not g.is_empty else [])
def angles(g):
    res=[]
    for ring in [g.exterior]+list(g.interiors):
        c=list(ring.coords)[:-1]; n=len(c)
        for i in range(n):
            a,b,d=c[i-1],c[i],c[(i+1)%n]
            v1=(a[0]-b[0],a[1]-b[1]); v2=(d[0]-b[0],d[1]-b[1])
            l1=math.hypot(*v1); l2=math.hypot(*v2)
            if l1<1e-6 or l2<1e-6: continue
            ang=math.degrees(math.acos(max(-1,min(1,(v1[0]*v2[0]+v1[1]*v2[1])/l1/l2))))
            res.append((ang,b,l1,l2))
    return res
plate, band, wu, cu, spaces = simulate(L)
for g,l in spaces:
    if not l: continue
    t=l[0]['type']; u=l[0].get('unit')
    if t=='balcony': continue
    A=g.area
    cov=g.buffer(-0.75).buffer(0.75).area/A
    op=g.buffer(-0.45,join_style=2).buffer(0.45,join_style=2)
    rest=[p for p in parts(g.difference(op)) if p.area>=0.35]
    mins=[a for a in angles(g) if a[0]<45 and min(a[2],a[3])>0.05]
    pinch=[p.area for p in parts(g.buffer(-1.067)) ]
    flag=[]
    if t=='living' and cov<0.89: flag.append('cov%.3f'%cov)
    if t=='bedroom' and cov<0.87: flag.append('cov%.3f'%cov)
    if rest: flag.append('narrow'+str([round(p.area,2) for p in rest]))
    if mins: flag.append('angle'+str([(round(a,1),tuple(round(v,2) for v in b)) for a,b,_,_ in mins]))
    if t=='living' and len([p for p in pinch if p>=6.5/4])>1: flag.append('pinch'+str([round(p,2) for p in pinch]))
    if flag: print(u,t,round(A,2),flag)
