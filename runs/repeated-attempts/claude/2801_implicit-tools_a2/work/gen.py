from inp import D
import math,json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
th=math.atan2(-2.08,12.96); c,s=math.cos(th),math.sin(th)
def toxy(p): u,v=p; return [round(u*c-v*s,2), round(u*s+v*c,2)]
def touv(p): x,y=p; return (x*c+y*s, -x*s+y*c)
F=0.5; M=48.52
WF,EF,EFS=0.85,13.52,14.3  # facade-band centre-ish lines
walls=[];labels=[];doors=[]
def W(path,t=0.12): walls.append((path,t))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def Dr(at,w=0.8,kind='room'): doors.append((at,w,kind))
cores=[(co['type'],Polygon([touv(p) for p in co['polygon']])) for co in D['cores']]
def core_b(typ,vmid):
    best=min([cb for t,cb in cores if t==typ],key=lambda P:abs(P.centroid.y-vmid)); return best.bounds
def half(mir):
    f=(lambda v:M-v) if mir else (lambda v:v)
    def P(path): return [(u,f(v)) for u,v in path]
    def w(path,t=0.12): W(P(path),t)
    def l(at,typ,un): L(P([at])[0],typ,un)
    def d(at,wd=0.8,kind='room'): Dr(P([at])[0],wd,kind)
    u0,u1=(3,2) if mir else (0,1)
    # stair bounds in local (south) frame
    sb=core_b('staircase',f(13.3)); lo,hi=(M-sb[3],M-sb[1]) if mir else (sb[1],sb[3])
    ys=lo-0.135; yn=hi+0.135
    w([(4.875,ys),(EFS,ys)],0.25); w([(4.875,yn),(EFS,yn)],0.25)
    w([(4.875,ys),(4.875,yn)],0.25)
    w([(WF,13.335),(4.875,13.335)],0.25)
    L(P([(7.0,12.6)])[0],'corridor',None)
    # demising mid
    w([(WF,24.26),(EF,24.26)],0.28)
    # kitchen shaft liner (unit u0)
    b=core_b('shaft',f(2.6)); 
    if mir: b=(b[0],M-b[3],b[2],M-b[1])
    g=0.012
    w([(b[0]-g-0.05,2.4),(b[0]-g-0.05,b[3]+g+0.05),(b[2]+g+0.05,b[3]+g+0.05),(b[2]+g+0.05,2.4)],0.1)
    b=core_b('shaft',f(24.0)); 
    if mir: b=(b[0],M-b[3],b[2],M-b[1])
    w([(b[0]-g-0.05,24.26),(b[0]-g-0.05,b[1]-g-0.05),(b[2]+g+0.05,b[1]-g-0.05),(b[2]+g+0.05,24.26)],0.1)
    # ---- unit u0
    w([(4.875,2.4),(4.875,6.8)],0)
    w([(4.875,6.8),(4.875,ys)])
    w([(8.3,2.4),(8.3,9.4)]); w([(8.3,10.6),(8.3,ys)])
    w([(10.2,2.4),(10.2,ys)])
    w([(8.3,4.6),(10.2,4.6)]); w([(4.875,6.8),(8.3,6.8)]); w([(4.875,9.4),(8.3,9.4)]); w([(4.875,10.6),(8.3,10.6)])
    w([(-0.45,9.0),(4.875,9.0)]); w([(10.2,7.4),(EF,7.4)])
    d((8.86,ys),0.9,'entrance'); d((4.875,10.0)); d((6.6,9.4)); d((6.6,10.6)); d((8.3,5.55),0.9); d((9.25,4.6)); d((10.2,8.4)); d((10.2,5.5))
    for at,t in [((2.9,5.5),'living'),((6.6,4.8),'kitchen'),((6.6,8.1),'bathroom'),((9.25,7.0),'corridor'),((2.9,11.2),'bedroom'),((6.6,11.3),'storeroom'),((9.25,3.4),'bathroom'),((11.8,9.6),'bedroom'),((11.8,5.0),'bedroom')]:
        l(at,t,u0)
    # ---- unit u1
    w([(4.875,yn),(4.875,20.0)]); w([(4.875,20.0),(4.875,24.26)],0)
    w([(8.3,yn),(8.3,16.2)]); w([(8.3,17.4),(8.3,24.26)])
    w([(10.2,yn),(10.2,24.26)])
    for vv in (16.2,17.4,20.0): w([(4.875,vv),(8.3,vv)])
    w([(8.3,21.5),(10.2,21.5)]); w([(WF,17.2),(4.875,17.2)]); w([(10.2,19.2),(EF,19.2)])
    d((8.86,yn),0.9,'entrance'); d((4.875,16.7)); d((6.6,16.2)); d((6.6,17.4)); d((8.3,20.75),0.9); d((9.25,21.5)); d((10.2,16.2)); d((10.2,20.4))
    for at,t in [((2.9,15.5),'bedroom'),((2.9,21.0),'living'),((6.6,22.0),'kitchen'),((6.6,18.7),'bathroom'),((6.6,15.5),'storeroom'),((9.25,18.0),'corridor'),((9.25,22.8),'bathroom'),((11.8,17.0),'bedroom'),((11.8,21.7),'bedroom')]:
        l(at,t,u1)
half(False); half(True)
# dedupe mid demising wall
seen=set(); W2=[]
for p,t in walls:
    k=json.dumps([[round(a,2) for a in q] for q in p])
    if k in seen: continue
    seen.add(k); W2.append((p,t))
out={"facade":F,
 "walls":[{"path":[toxy(q) for q in p],"thickness":t} for p,t in W2],
 "labels":[dict(at=toxy(a),type=t,**({"unit":u} if u is not None else {})) for a,t,u in labels],
 "doors":[{"at":toxy(a),"width":w,"kind":k} for a,w,k in doors]}
json.dump(out,open('layout.json','w'))
