import json, math
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union
import build2 as B
inp=B.inp

# parameters
CL=6.6; CR=7.95; v_bot=6.9; v2top=26.5; v3L=40.5
S2=B.S2; S3=B.S3; S1=B.S1
RIGHT=12.55

def rooms():
    cells=[]
    def add(poly,ty,u=None):
        p=B.clip(poly)
        for g in (p.geoms if hasattr(p,'geoms') else [p]):
            if g.area>0.05: cells.append((g,ty,u))
    # ---- corridor ----
    corr=box(CL,v_bot,CR,S3[3]).union(box(0,v_bot,CL,S2[1])).union(box(0,S2[1],S2[0],S2[3])).union(box(S2[2],8.7,CL,10.0)).union(box(S3[2],25.3,CL,26.6))
    add(corr,'corridor',None)
    # ---- unit4 (2.5) bottom band v0..v_bot ----
    u4=box(0,0,RIGHT,v_bot)
    add(u4.intersection(box(0,0,4.6,v_bot)),'bedroom',4)        # bedroom left
    add(u4.intersection(box(4.6,0,RIGHT,4.3)),'living',4)       # living
    add(u4.intersection(box(4.6,4.3,6.0,v_bot)),'corridor',4)   # hall
    add(u4.intersection(box(6.0,4.3,8.6,v_bot)),'bathroom',4)
    add(u4.intersection(box(8.6,4.3,RIGHT,v_bot)),'kitchen',4)
    # ---- unit1 (3.5) mid-left ----
    u1=box(0,S2[3],CL,S3[1])
    add(u1.intersection(box(0,10.57,4.8,12.8)),'corridor',1)    # hall (entrance from S2 top)
    add(u1.intersection(box(0,12.8,4.8,16.5)),'bedroom',1)
    add(u1.intersection(box(0,16.5,4.8,21.0)),'living',1)
    add(u1.intersection(box(0,21.0,4.8,30)),'bedroom',1)
    add(u1.intersection(box(4.8,10.57,CL,16.0)),'kitchen',1)
    add(u1.intersection(box(4.8,16.0,CL,30)),'bathroom',1)
    # ---- unit2 (3.5) right-lower ----
    u2=box(CR,v_bot,RIGHT,v2top)
    add(u2.intersection(box(CR,v_bot,10.8,11.0)),'living',2)
    add(u2.intersection(box(10.8,v_bot,RIGHT,11.0)),'kitchen',2)
    add(u2.intersection(box(CR,11.0,10.8,16.5)),'bedroom',2)
    add(u2.intersection(box(10.8,11.0,RIGHT,16.5)),'balcony',2)
    add(u2.intersection(box(CR,16.5,10.8,21.0)),'bathroom',2)
    add(u2.intersection(box(10.8,16.5,RIGHT,21.0)),'corridor',2)
    add(u2.intersection(box(CR,21.0,RIGHT,v2top)),'bedroom',2)
    # ---- unit3 (3.5) upper-left ----
    u3=box(0,S3[3],CL,v3L)
    add(u3.intersection(box(0,27.13,4.8,29.3)),'corridor',3)    # hall (entrance S3 top)
    add(u3.intersection(box(0,29.3,4.8,33.0)),'bedroom',3)
    add(u3.intersection(box(0,33.0,4.8,37.0)),'living',3)
    add(u3.intersection(box(0,37.0,4.8,41)),'bedroom',3)
    add(u3.intersection(box(4.8,27.13,CL,33.0)),'kitchen',3)
    add(u3.intersection(box(4.8,33.0,CL,41)),'bathroom',3)
    # ---- unit0 (5.5) right-upper + top + upper-left-top ----
    u0=box(CR,v2top,RIGHT,50).union(box(0,v3L,CL,50)).union(box(CL,S3[3],CR,50)).union(box(0,S1[3],RIGHT,50))
    add(u0.intersection(box(CR,0,10.8,30.0)).intersection(box(0,v2top,RIGHT,30)),'bedroom',0)
    add(u0.intersection(box(10.8,v2top,RIGHT,30.0)),'balcony',0)
    add(u0.intersection(box(CR,30.0,10.8,35.0)),'bedroom',0)
    add(u0.intersection(box(10.8,30.0,RIGHT,35.0)),'bathroom',0)
    add(u0.intersection(box(CR,35.0,RIGHT,41.275)),'corridor',0)
    add(u0.intersection(box(0,41.275,5.0,46.0)),'bedroom',0)
    add(u0.intersection(box(5.0,41.275,9.0,50)),'living',0)
    add(u0.intersection(box(9.0,41.275,RIGHT,46.0)),'kitchen',0)
    add(u0.intersection(box(0,46.0,5.0,50)),'bedroom',0)
    add(u0.intersection(box(9.0,46.0,RIGHT,50)),'bathroom',0)
    add(u0.intersection(box(0,v3L,5.0,41.275)),'storeroom',0)
    return cells

cells=rooms()
walls=B.derive(cells)
# exact net per cell: area - sum over walls (th/2 * length(wall on cell boundary))
wlines=[(LineString([a,b]),th) for (a,b),th,c1,c2 in walls]
rep=[]; ua={}
for p,ty,u in cells:
    b=p.boundary
    sub=sum(th/2*ln.intersection(b).length for ln,th in wlines)
    net=p.area-sub
    rep.append((ty,u,net,p))
    if u is not None and ty!='balcony': ua[u]=ua.get(u,0)+net
for ty,u,a,p in rep: print(f'{ty:10s} u={u} {a:6.2f}')
print('--- units ---')
for u in sorted(ua):
    tgt=inp['programme'][u]['net_area']
    print(f'unit{u}: {ua[u]:6.2f} tgt{tgt} dev{100*(ua[u]-tgt)/tgt:+5.1f}%')
corr=[a for ty,u,a,p in rep if ty=='corridor' and u is None]
print('corridor',round(sum(corr),1),'cells',len(cells))
