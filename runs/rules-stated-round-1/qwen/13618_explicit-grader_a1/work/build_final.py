import json, math
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union
import build2 as B
inp=B.inp
CL=6.6; CR=8.0; v_bot=6.85; v2top=26.5; v3L=40.5
S2=B.S2; S3=B.S3; S1=B.S1
RIGHT=12.55
cells=[]; doors=[]
def add(poly,ty,u=None):
    p=B.clip(poly)
    for g in (p.geoms if hasattr(p,'geoms') else [p]):
        if g.area>0.05: cells.append((g,ty,u))
def D(at,w,k): doors.append((at,w,k))

# ---- public corridor (open to stairs) ----
corr=box(CL,v_bot,CR,S3[3]).union(box(0,v_bot,CL,S2[1])).union(box(0,S2[1],S2[0],S2[3])).union(box(S2[2],8.6,CL,10.1)).union(box(S3[2],25.2,CL,26.7)).union(box(CL,S3[3],CR,38.0))
add(corr,'corridor',None)
# ---- unit4 (2.5) clean bottom band ----
u4=box(0,0,RIGHT,v_bot)
add(u4.intersection(box(0,0,4.6,v_bot)),'bedroom',4)
add(u4.intersection(box(4.6,0,RIGHT,4.3)),'living',4)
add(u4.intersection(box(4.6,4.3,6.0,v_bot)),'corridor',4)
add(u4.intersection(box(6.0,4.3,8.6,v_bot)),'bathroom',4)
add(u4.intersection(box(8.6,4.3,RIGHT,v_bot)),'kitchen',4)
D((5.3,v_bot),1.0,'entrance'); D((5.3,4.3),0.85,'room'); D((4.6,3.0),0.85,'room'); D((10.5,4.3),0.8,'room'); D((6.0,5.6),0.8,'room')
# ---- unit1 (3.5) mid-left, entrance on S2 top ----
u1=box(0,S2[3],CL,S3[1])
add(u1.intersection(box(0,10.57,6.6,11.8)),'corridor',1)
add(u1.intersection(box(0,11.8,4.5,19.0)),'living',1)
add(u1.intersection(box(4.5,11.8,6.6,15.0)),'kitchen',1)
add(u1.intersection(box(4.5,15.0,6.6,19.0)),'bathroom',1)
add(u1.intersection(box(0,19.0,3.3,24.72)),'bedroom',1)
add(u1.intersection(box(3.3,19.0,6.6,24.72)),'bedroom',1)
D((3.5,10.57),1.0,'entrance'); D((2.0,11.8),0.85,'room'); D((4.5,17.0),0.8,'room'); D((1.6,19.0),0.85,'room'); D((4.0,19.0),0.85,'room')
# ---- unit2 (3.5) right-lower ----
u2=box(CR,v_bot,RIGHT,v2top)
add(u2.intersection(box(CR,v_bot,10.8,12.0)),'bedroom',2)
add(u2.intersection(box(10.8,v_bot,RIGHT,12.0)),'balcony',2)
add(u2.intersection(box(CR,12.0,RIGHT,18.0)),'living',2)
add(u2.intersection(box(CR,18.0,9.4,22.5)),'corridor',2)
add(u2.intersection(box(9.4,18.0,RIGHT,20.5)),'kitchen',2)
add(u2.intersection(box(9.4,20.5,RIGHT,22.5)),'bathroom',2)
add(u2.intersection(box(CR,22.5,RIGHT,v2top)),'bedroom',2)
D((CR,15.0),1.0,'entrance'); D((9.0,12.0),0.85,'room'); D((10.8,9.5),0.8,'room'); D((9.0,18.0),0.85,'room'); D((9.4,19.2),0.8,'room'); D((9.4,21.5),0.8,'room'); D((9.0,22.5),0.85,'room')
# ---- unit3 (3.5) upper-left, entrance via connector corridor ----
u3=box(0,27.0,CL,v3L)
add(u3.intersection(box(4.2,27.0,5.2,40.5).union(box(0,27.0,6.6,28.5))),'corridor',3)  # hall + entrance strip
add(u3.intersection(box(5.2,28.5,6.6,31.2)),'kitchen',3)
add(u3.intersection(box(5.2,31.2,6.6,35.0)),'bathroom',3)
add(u3.intersection(box(0,28.5,4.2,32.5)),'living',3)
add(u3.intersection(box(0,32.5,4.2,36.5)),'bedroom',3)
add(u3.intersection(box(0,36.5,4.2,40.5)),'bedroom',3)
add(u3.intersection(box(5.2,35.0,6.6,40.5)),'storeroom',3)
D((6.6,27.8),1.0,'entrance'); D((4.2,30.5),0.85,'room'); D((5.2,30.0),0.8,'room'); D((5.2,33.2),0.8,'room'); D((4.2,36.3),0.85,'room'); D((4.2,39.5),0.85,'room'); D((5.2,38.0),0.8,'room')
# ---- unit0 (5.5) right wing + top ----
u0=box(CR,v2top,RIGHT,50).union(box(0,v3L,CL,50)).union(box(CL,38.0,CR,50)).union(box(0,S1[3],RIGHT,50))
add(u0.intersection(box(CR,v2top,9.3,41.275).union(box(CL,38.0,CR,41.275))),'corridor',0)
add(u0.intersection(box(9.3,v2top,RIGHT,30.0)),'bedroom',0)
add(u0.intersection(box(9.3,30.0,RIGHT,34.0)),'bedroom',0)
add(u0.intersection(box(9.3,34.0,RIGHT,38.0)),'bathroom',0)
add(u0.intersection(box(9.3,38.0,RIGHT,41.275)),'balcony',0)
add(u0.intersection(box(0,41.275,5.5,46.5)),'bedroom',0)
add(u0.intersection(box(0,46.5,5.5,50)),'bedroom',0)
add(u0.intersection(box(5.5,41.275,9.0,50)),'living',0)
add(u0.intersection(box(9.0,41.275,10.8,46.5)),'kitchen',0)
add(u0.intersection(box(10.8,41.275,RIGHT,46.5)),'balcony',0)
add(u0.intersection(box(9.0,46.5,RIGHT,50)),'bathroom',0)
add(u0.intersection(box(0,v3L,6.6,41.275)),'storeroom',0)
D((5.49,41.8),1.0,'entrance'); D((8.5,41.275),0.85,'room'); D((9.3,28.0),0.85,'room'); D((9.3,30.5),0.85,'room'); D((9.3,36.0),0.8,'room'); D((9.3,40.0),0.8,'room'); D((5.5,44.0),0.85,'room'); D((5.5,48.0),0.85,'room'); D((9.0,48.0),0.8,'room'); D((1.5,41.275),0.8,'room'); D((10.8,44.0),0.8,'room')

walls=B.derive(cells)
open_edges=[((4.5,11.8),(4.5,15.0)),((9.0,41.275),(9.0,46.5))]
def is_open(a,b):
    for oa,ob in open_edges:
        if math.hypot(a[0]-oa[0],a[1]-oa[1])<0.06 and math.hypot(b[0]-ob[0],b[1]-ob[1])<0.06: return True
        if math.hypot(a[0]-ob[0],a[1]-ob[1])<0.06 and math.hypot(b[0]-oa[0],b[1]-oa[1])<0.06: return True
    return False
def is_core(c): return c==(None,None)
def is_corr(c): return c[0]=='corridor' and c[1] is None
wall_out=[]; wlines=[]
for (a,b),th,c1,c2 in walls:
    if is_open(a,b): th=0.0
    elif (is_corr(c1) and is_core(c2)) or (is_corr(c2) and is_core(c1)):
        continue
    elif c1[1] is None or c2[1] is None: th=0.15
    wall_out.append({'path':[B.from_frame(a),B.from_frame(b)],'thickness':round(th,2)})
    wlines.append((LineString([a,b]),th))
labels=[]
for p,ty,u in cells:
    if ty=='living' and u==4: pt=(8.5,2.5)
    else:
        rp=p.representative_point(); pt=(rp.x,rp.y)
    labels.append({'at':B.from_frame(pt),'type':ty,**({'unit':u} if u is not None else {})})
doors_out=[{'at':B.from_frame(at),'width':w,'kind':k} for at,w,k in doors]
# gently snap only doors that are off their wall (rounding), leave valid ones untouched
osegs=[]
for w in wall_out:
    pa=w['path']
    for a,b in zip(pa[:-1],pa[1:]): osegs.append((a,b))
for d in doors_out:
    pt=d['at']; best=None; bd=1e9
    for a,b in osegs:
        ax,ay=a; bx,by=b; dx=bx-ax; dy=by-ay; L2=dx*dx+dy*dy
        if L2<1e-9: continue
        tt=((pt[0]-ax)*dx+(pt[1]-ay)*dy)/L2; tt=max(0,min(1,tt))
        px=ax+tt*dx; py=ay+tt*dy; dd=math.hypot(pt[0]-px,pt[1]-py)
        if dd<bd: bd=dd; best=(round(px,2),round(py,2))
    if bd>0.02 and best: d['at']=best
json.dump({'facade':0.3,'walls':wall_out,'labels':labels,'doors':doors_out},open('layout.json','w'))
ua={}; rep=[]
for p,ty,u in cells:
    b=p.boundary; sub=sum(th/2*ln.intersection(b).length for ln,th in wlines)
    net=p.area-sub; rep.append((ty,u,net))
    if u is not None and ty!='balcony': ua[u]=ua.get(u,0)+net
for u in sorted(ua):
    tgt=inp['programme'][u]['net_area']; print(f'unit{u}: {ua[u]:6.2f} tgt{tgt} dev{100*(ua[u]-tgt)/tgt:+5.1f}%')
print('corridor',round(sum(a for ty,u,a in rep if ty=='corridor' and u is None),1),'walls',len(wall_out),'doors',len(doors_out))
