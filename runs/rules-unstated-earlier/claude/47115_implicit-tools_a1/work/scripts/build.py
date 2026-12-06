import sys; sys.path.insert(0,'/home/agent/work/scripts')
from geo import *
from shapely.ops import polylabel
import shapely
FP=shapely.set_precision(F,1e-3)
def SP(g): return shapely.set_precision(g,1e-3)
def U(*bs): return unary_union([box(*b) for b in bs])
class Plan:
    def __init__(s): s.units=[]; s.pub=[]; s.doors=[]; s.open=set(); s.extra_walls=[]
def polys(g):
    if g.is_empty: return Polygon()
    if g.geom_type in ('Polygon','MultiPolygon'): return g
    ps=[x for x in getattr(g,'geoms',[]) if x.geom_type in ('Polygon','MultiPolygon')]
    return unary_union(ps) if ps else Polygon()
def build(plan, render_fn=None):
    assigned=Polygon()
    cells=[]  # (name, unit, type, geom)
    # public first
    regions={}
    for name,g in plan.pub:
        r=SP(SP(g).intersection(FP).difference(assigned)); assigned=SP(assigned.union(r))
        cells.append((name,None,'corridor',r))
    for u in plan.units:
        r=SP(SP(u['region']).intersection(FP).difference(assigned)); assigned=SP(assigned.union(r))
        regions[u['unit']]=r
        ra=Polygon()
        for (name,typ,g) in u['rooms']:
            if g=='rest': c=SP(r.difference(ra))
            else: c=SP(SP(g).intersection(r).difference(ra))
            ra=SP(ra.union(c))
            cells.append((name,u['unit'],typ,c))
    left=SP(FP.difference(assigned))
    out=[]; frags=[]
    for (n,un,t,g) in cells:
        g=polys(g)
        if g.is_empty: print('EMPTY',n); continue
        if g.geom_type=='MultiPolygon':
            parts=sorted(g.geoms,key=lambda p:-p.area)
            for p in parts[1:]:
                if p.area>0.3: print('WARN multipart',n,round(p.area,2),p.representative_point())
                frags.append(p)
            g=parts[0]
        out.append([n,un,t,g])
    cells=out
    lp=polys(left)
    frags+= list(lp.geoms) if lp.geom_type=='MultiPolygon' else ([lp] if not lp.is_empty else [])
    for fr in frags:
        if fr.area>0.3: print('WARN leftover',round(fr.area,2),fr.representative_point())
        best=None;bl=0
        fb=fr.buffer(1e-4)
        for c in cells:
            L=c[3].boundary.intersection(fb).length
            if L>bl: bl=L;best=c
        if best is not None: best[3]=polys(shapely.set_precision(best[3].union(fr),1e-3))
        if best is not None and best[3].geom_type=='MultiPolygon': best[3]=max(best[3].geoms,key=lambda p:p.area)
    cells=[tuple(c) for c in cells]
    walls=[]
    for c in CB: walls.append((list(c.exterior.coords),0.2))
    for i in range(len(cells)):
        for j in range(i+1,len(cells)):
            a=cells[i];b=cells[j]
            if a[3].is_empty or b[3].is_empty: continue
            sh=a[3].boundary.intersection(b[3].buffer(1e-3))
            for l in lines(sh):
                if l.length<0.05: continue
                if a[1] is not None and a[1]==b[1]:
                    t=0 if frozenset((a[0],b[0])) in plan.open else 0.12
                else: t=0.25
                walls.append((list(l.coords),t))
    for (p,t) in plan.extra_walls: walls.append((p,t))
    byname={c[0]:c for c in cells}
    doors=[]
    for (a,b,kind,w,hint) in plan.doors:
        ga=byname[a][3]
        gb=CB[b] if isinstance(b,int) else byname[b][3]
        sh=unary_union([l for l in lines(ga.boundary.intersection(gb.buffer(1e-3))) if l.length>0.05])
        if sh.is_empty: print('NO SHARED',a,b); continue
        p=sh.interpolate(sh.project(Point(hint)))
        doors.append(((p.x,p.y),w,kind,a,b))
    for (p,w) in getattr(plan,'elev_doors',[]): doors.append((p,w,'room','elev','stair'))
    labels=[]
    for (n,un,t,g) in cells:
        sh=g.buffer(-0.25)
        if sh.is_empty: sh=g.buffer(-0.1)
        if sh.geom_type=='MultiPolygon': sh=max(sh.geoms,key=lambda p:p.area)
        p=polylabel(sh,0.01)
        labels.append(((p.x,p.y),t,un,n))
    return cells,walls,doors,labels,left
def emulate(walls,labels,rnd=True):
    bands=[]
    for p,t in walls:
        ls=LineString(p)
        bands.append(ls.buffer(max(t,0.004)/2,cap_style=2,join_style=2))
    W=unary_union(bands)
    sp=INNER.difference(W).difference(unary_union(CORES))
    comps=list(sp.geoms) if sp.geom_type=='MultiPolygon' else [sp]
    res={}
    for (pt,t,un,n) in labels:
        P=Point(pt)
        hit=[k for k,c in enumerate(comps) if c.contains(P)]
        if len(hit)!=1: print('LABEL MISS',n,pt); continue
        res.setdefault(hit[0],[]).append(n)
    for k,c in enumerate(comps):
        if k not in res and c.area>0.2: print('UNLABELED comp',round(c.area,2),c.representative_point())
        if k in res and len(res[k])>1: print('MULTI LABEL',res[k])
    area={}
    for k,ns in res.items(): area[ns[0]]=comps[k].area
    return area,comps,W
