import emu
from shapely.geometry import Polygon
from shapely.ops import unary_union
R=0.35
def clusters():
    cps=[p for _,p in emu.core_polys()]
    U=unary_union([p.buffer(R,join_style=1) for p in cps])
    comps=list(U.geoms) if hasattr(U,'geoms') else [U]
    out=[]
    for c in comps:
        mem=[p for p in cps if p.intersects(c)]
        closed=unary_union(mem).buffer(R,join_style=1).buffer(-R,join_style=1)
        closed=unary_union([closed]+mem)
        if closed.geom_type!='Polygon': closed=max(closed.geoms,key=lambda g:g.area)
        out.append((len(mem),Polygon(closed.exterior)))
    return out
if __name__=='__main__':
    for n,c in clusters():
        b=c.bounds
        print(n,[round(x,2) for x in b], round(c.area,2))
