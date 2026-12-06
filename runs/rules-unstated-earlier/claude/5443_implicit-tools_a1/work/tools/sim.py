import json,math,sys
exec(open('/home/agent/work/inp.py').read())
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split, polygonize
FAC=0.3
def build(walls,labels,doors,glob=False):
    P=Polygon([tol(p) for p in outline]) if not glob else Polygon(outline)
    C=[Polygon([tol(p) for p in co]) if not glob else Polygon(co) for co in cores]
    inner=P.buffer(-FAC,join_style=2)
    ws=[]; zs=[]
    for w in walls:
        if w['t']>0:
            ws.append(LineString(w['p']).buffer(w['t']/2,cap_style=2,join_style=2))
        else: zs.append(LineString(w['p']))
    free=inner.difference(unary_union(C+ws))
    polys=list(free.geoms) if hasattr(free,'geoms') else [free]
    # split by zero lines
    if zs:
        lines=unary_union([p.boundary for p in polys]+zs)
        cand=list(polygonize(lines))
        polys=[c for c in cand if free.contains(c.representative_point()) and c.area>1e-4]
    return P,C,inner,ws,polys
def analyze(walls,labels,doors,glob=False,verbose=True):
    P,C,inner,ws,polys=build(walls,labels,doors,glob)
    sp=[None]*len(polys)
    for i,l in enumerate(labels):
        pt=Point(l['at']); hit=[j for j,p in enumerate(polys) if p.contains(pt)]
        if len(hit)!=1: print('LABEL MISS',l,hit)
        else:
            j=hit[0]
            if sp[j] is not None: print('DOUBLE LABEL',l,sp[j])
            sp[j]=(l['type'],l.get('unit'))
    unl=[(round(p.area,2),[round(c,1) for c in p.centroid.coords[0]]) for j,p in enumerate(polys) if sp[j] is None]
    if unl: print('UNLABELED',unl)
    ua={}
    for j,p in enumerate(polys):
        if sp[j] is None: continue
        t,u=sp[j]
        if verbose: print(f'  {str(u):4} {t:10} {p.area:6.2f}  min-width~{2*p.area/p.length:.2f}')
        if t!='balcony' and u is not None: ua[u]=ua.get(u,0)+p.area
    return polys,sp,ua
def nearest_wall(walls,pt):
    best=None
    for wi,w in enumerate(walls):
        if w['t']<=0: continue
        p=w['p']
        for k in range(len(p)-1):
            a,b=p[k],p[k+1]
            seg=LineString([a,b]); d=seg.distance(Point(pt))
            if d<=w['t']/2+1e-3 and (best is None or d<best[0]): best=(d,wi,a,b)
    return best
def space_at(polys,sp,C,pt):
    P_=Point(pt)
    for j,p in enumerate(polys):
        if p.contains(P_): return sp[j] if sp[j] else ('UNLAB',j)
    for i,c in enumerate(C):
        if c.contains(P_): return ('CORE',i)
    return None
def check_doors(walls,labels,doors,polys,sp,C):
    class _G:
        def __init__(s): s.par={}
        def add_node(s,a): s.par.setdefault(a,a)
        def f(s,a):
            s.add_node(a)
            while s.par[a]!=a: a=s.par[a]
            return a
        def add_edge(s,a,b): s.par[s.f(a)]=s.f(b)
    G=_G(); ent={}
    ok=True
    for d in doors:
        nw=nearest_wall(walls,d['at'])
        if nw is None: print('DOOR NOT IN WALL',d); ok=False; continue
        _,wi,a,b=nw; t=walls[wi]['t']
        L_=math.dist(a,b); ux,uy=(b[0]-a[0])/L_,(b[1]-a[1])/L_; nx_,ny_=-uy,ux
        x,y=d['at']; res=[]
        for s_ in (-1,1):
            sides=[]
            for e in (-d['w']/2+0.05,0,d['w']/2-0.05):
                q=(x+ux*e+s_*nx_*(t/2+0.06), y+uy*e+s_*ny_*(t/2+0.06))
                sides.append(space_at(polys,sp,C,q))
            if len(set(map(str,sides)))!=1: print('DOOR SIDE INCONSISTENT',d,sides); ok=False
            res.append(sides[1])
        A,B=res
        print('door',d['k'],d['at'],A,B)
        if d['k']=='entrance':
            u=[r for r in res if r and r[0]!='CORE' and r[1] is not None]
            pub=[r for r in res if r and (r[0]=='CORE' or (r[0]=='corridor' and r[1] is None))]
            if len(u)!=1 or len(pub)!=1: print('BAD ENTRANCE',d,res); ok=False
            else: ent[u[0][1]]=u[0]
        else:
            if not(A and B and A[0] not in('CORE','UNLAB') and B[0] not in ('CORE','UNLAB') and A[1]==B[1]): print('BAD ROOM DOOR',d,res); ok=False
            else: G.add_edge(A,B)
    # zero walls adjacency
    for j,p in enumerate(polys):
        for k,q in enumerate(polys):
            if k<=j or sp[j] is None or sp[k] is None: continue
            if p.intersection(q).length>0.5:
                if sp[j][1]!=sp[k][1]: print('UNITS TOUCH WITHOUT WALL',sp[j],sp[k]); ok=False
                else: G.add_edge(sp[j],sp[k])
    for s_ in sp:
        if s_ and s_[1] is not None:
            G.add_node(s_)
            if s_[1] not in ent: print('NO ENTRANCE',s_[1]); ok=False; continue
            if G.f(ent[s_[1]])!=G.f(s_): print('UNREACHABLE',s_); ok=False
    # rooms touching cores
    for j,p in enumerate(polys):
        for c in C:
            if sp[j] and p.distance(c)<0.02: print('ROOM TOUCHES CORE',sp[j])
    return ok
