import sys, json
from build import *
def simulate(W,L,D,fac=FAC,show=True):
    P=Polygon([tol(p) for p in d['outline']])
    I=P.buffer(-fac,join_style=2)
    cores=[]
    for co in d['cores']:
        pp=co['polygon']
        if isinstance(pp,dict): cp=Polygon([tol(q) for q in pp['exterior']],[[tol(q) for q in h] for h in pp['holes']])
        else: cp=Polygon([tol(q) for q in pp])
        cores.append(cp)
    corepoly=unary_union([Polygon(c.exterior) for c in cores])
    wp=[]
    for path,t in W:
        ls=LineString(path)
        wp.append(ls.buffer(max(t,0.001)/2,cap_style=2,join_style=2))
    WU=unary_union(wp)
    free=I.difference(WU).difference(corepoly)
    parts=list(free.geoms) if hasattr(free,'geoms') else [free]
    res={}
    unl=[]
    for g in parts:
        ls=[l for l in L if g.contains(Point(l[0]))]
        if len(ls)!=1:
            if g.area>0.05: unl.append((round(g.area,2),len(ls),[round(x,2) for x in g.representative_point().coords[0]], [l[1:] for l in ls]))
            continue
        _,typ,u=ls[0]
        res.setdefault(u,[]).append((typ,round(g.area,2),g))
    if show:
        for u in sorted(res,key=lambda x:(x is None, x if x is not None else 0)):
            print(u, round(sum(a for _,a,_ in res[u]),2), [(t,a) for t,a,_ in res[u]])
        print('problems',unl)
    cov=(P.area- sum(a for u in res for _,a,_ in res[u]) - corepoly.area)
    return res,unl,P,I,WU,corepoly
if __name__=='__main__':
    W,L,D=build(pl,pr)
    simulate(W,L,D)
