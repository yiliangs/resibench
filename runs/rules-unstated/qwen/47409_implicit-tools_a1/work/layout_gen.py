import json, numpy as np, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import *

P = dict(
    sw_north = 4.05,
    ne_south = 5.25,
    uA0=7.94, uAx=11.65,
    uB0=24.76, uB1=29.27,
    uC0=42.36, uC1=46.12,
    extA_top=7.0, extB_top=6.3, extC_top=7.0,
    ext_s=3.3,
    bal0=12.25, bal1=12.35,   # v of balcony wall for end units (99 = no balcony)
)
if len(sys.argv)>1: P.update(json.loads(sys.argv[1]))

ROOMS=[]
def R(rid,unit,typ,rects): ROOMS.append((rid,unit,typ,[list(r) for r in rects]))

SWN=P['sw_north']; NES=P['ne_south']; ES=P['ext_s']
# ---------------- public ----------------
pub=[
 [P['uA0'],-2.0,10.45,4.11],
 [10.45,ES,P['uAx'],P['extA_top']],
 [P['uAx'],SWN,P['uB0'],NES],
 [25.76,-2.0,28.27,4.24],
 [P['uB0'],ES,25.76,P['extB_top']],
 [28.27,ES,P['uB1'],NES],
 [25.76,4.24,26.64,5.34],
 [P['uB1'],SWN,P['uC0'],NES],
 [43.56,-2.0,P['uC1'],4.11],
 [P['uC0'],ES,43.56,P['extC_top']],
]
R("pub",None,"corridor",pub)

# ---------------- end units ----------------
def end_unit(uid,u0,u1,balv,entrance_side):
    span=u1-u0
    def fx(f): return u0+f*span
    # rows
    r1=3.0; r2=5.6; r3=7.6
    bx=fx(0.47)
    R(f"{uid}b1",uid,"bedroom",[[u0,-2.0,bx,r1]])
    R(f"{uid}b2",uid,"bedroom",[[bx,-2.0,u1,r1]])
    if entrance_side=='E':
        R(f"{uid}ba",uid,"bathroom",[[u0,r1,fx(0.30),r2]])
        R(f"{uid}st",uid,"storeroom",[[u0,r2,fx(0.30),r3]])
        R(f"{uid}ha",uid,"corridor",[[fx(0.30),r1,u1,r2]])
        R(f"{uid}ki",uid,"kitchen",[[fx(0.30),r2,u1,r3]])
    else:
        R(f"{uid}ba",uid,"bathroom",[[fx(0.70),r1,u1,r2]])
        R(f"{uid}st",uid,"storeroom",[[fx(0.70),r2,u1,r3]])
        R(f"{uid}ha",uid,"corridor",[[u0,r1,fx(0.70),r2]])
        R(f"{uid}ki",uid,"kitchen",[[u0,r2,fx(0.70),r3]])
    if balv<90:
        R(f"{uid}li",uid,"living",[[u0,r3,u1,balv]])
        R(f"{uid}bal",uid,"balcony",[[u0,balv,u1,14.7]])
    else:
        R(f"{uid}li",uid,"living",[[u0,r3,u1,14.7]])
end_unit(0,0.0,P['uA0'],P['bal0'],'E')
end_unit(1,P['uC1'],54.6,P['bal1'],'W')

# ---------------- middle units ----------------
def split_notch(rects,nx0,nx1,vlo,vhi):
    out=[]
    for r in rects:
        a0,v0,a1,v1=r
        if nx1<=a0 or nx0>=a1 or v1<=vlo or v0>=vhi: out.append(r); continue
        if a0<nx0: out.append([a0,v0,nx0,v1])
        if a1>nx1: out.append([nx1,v0,a1,v1])
        if v0<vlo: out.append([max(a0,nx0),v0,min(a1,nx1),vlo])
        if v1>vhi: out.append([max(a0,nx0),vhi,min(a1,nx1),v1])
    return out

def sw_unit(uid,u0,u1,notches,mirror):
    span=u1-u0
    fr=[0.219,0.349,0.505,0.779]
    xs=[u0+f*span for f in fr]
    if mirror: xs=[u0+u1-x for x in xs]
    xa,xb,xc,xd=xs
    def between(p,q,v0,v1): return [[min(p,q),v0,max(p,q),v1]]
    bedA=between(u0,xa,-2.0,SWN) if not mirror else between(xa,u1,-2.0,SWN)
    bedB=between(xd,u1,-2.0,SWN) if not mirror else between(u0,xd,-2.0,SWN)
    bath=between(xa,xb,-2.0,1.0)
    hall=between(xa,xb,1.0,SWN)
    kit =between(xb,xc,-2.0,SWN)
    liv =between(xc,xd,-2.0,SWN)
    allr=[bedA,bath,hall,kit,liv,bedB]
    for nx0,nx1 in notches:
        allr=[split_notch(rr,nx0,nx1,ES,SWN) for rr in allr]
    for nm,rr,typ in zip(["bA","ba","ha","ki","li","bB"],allr,
                         ["bedroom","bathroom","corridor","kitchen","living","bedroom"]):
        R(f"{uid}{nm}",uid,typ,rr)
    return xs

def ne_unit(uid,u0,u1,notches,mirror):
    span=u1-u0
    fr=[0.271,0.454,0.637,0.819]
    xs=[u0+f*span for f in fr]
    if mirror: xs=[u0+u1-x for x in xs]
    xs=sorted(xs)
    if not mirror:
        liv=[[u0,NES,xs[0],14.7]]
        edges=[xs[0]]+xs[1:]+[u1]
        i0,i1=xs[0],u1
    else:
        liv=[[xs[3],NES,u1,14.7]]
        edges=[u0]+xs[:3]+[xs[3]]
        i0,i1=u0,xs[3]
    beds=[[edges[i],8.0,edges[i+1],14.7] for i in range(4)]
    if not mirror:
        c1,c2,c3=0.25,0.55,0.78
        kx=i0+(i1-i0)*c1; hx=i0+(i1-i0)*c2; bx=i0+(i1-i0)*c3
        kit=[[i0,NES,kx,8.0]]
        hall=[[kx,NES,hx,8.0],[hx,7.0,i1,8.0]]
        bath=[[hx,NES,bx,7.0]]
        sto=[[bx,NES,i1,7.0]]
    else:
        c1,c2,c3=0.22,0.45,0.75
        bx=i0+(i1-i0)*c1; hx=i0+(i1-i0)*c2; kx=i0+(i1-i0)*c3
        sto=[[i0,NES,bx,7.0]]
        bath=[[bx,NES,hx,7.0]]
        hall=[[hx,NES,kx,8.0],[i0,7.0,hx,8.0]]
        kit=[[kx,NES,i1,8.0]]
    groups=[("li",liv,"living")]+[(f"b{i+1}",[beds[i]],"bedroom") for i in range(4)]+[
        ("ki",kit,"kitchen"),("ha",hall,"corridor"),("ba",bath,"bathroom"),("st",sto,"storeroom")]
    for nx0,nx1,top in notches:
        groups=[(nm,split_notch(rr,nx0,nx1,NES,top),typ) for nm,rr,typ in groups]
    for nm,rr,typ in groups: R(f"{uid}{nm}",uid,typ,rr)
    return xs

sw4=sw_unit(4,10.45,25.76,[(10.45,P['uAx']),(P['uB0'],25.76)],False)
sw5=sw_unit(5,28.27,43.56,[(28.27,P['uB1']),(P['uC0'],43.56)],True)
ne2=ne_unit(2,10.45,25.76,[(10.45,P['uAx'],P['extA_top']),(P['uB0'],25.76,P['extB_top'])],False)
ne3=ne_unit(3,28.27,43.56,[(P['uC0'],43.56,P['extC_top'])],True)

# ---------------- walls ----------------
def room_at(pt, exclude=None):
    for rid,unit,typ,rects in ROOMS:
        if rid==exclude: continue
        for r in rects:
            if r[0]-1e-9<=pt[0]<=r[2]+1e-9 and r[1]-1e-9<=pt[1]<=r[3]+1e-9:
                return rid,unit,typ
    return None
OPEN={("0ki","0li"),("1ki","1li"),("4ki","4li"),("5ki","5li"),("2ki","2li"),("3ki","3li")}
def thick(u1,u2,r1,r2,t1,t2):
    if r1==r2: return None
    if u1 is None and u2 is None: return None
    if tuple(sorted([r1,r2])) in OPEN: return 0.0
    if t1=="balcony" or t2=="balcony": return 0.30
    if u1!=u2: return 0.20
    return 0.10
segs=[]; STEP=0.05
for rid,unit,typ,rects in ROOMS:
    for r in rects:
        a0,v0,a1,v1=r
        for orient,c,s0,s1,sgn in [('v',a0,v0,v1,-1),('v',a1,v0,v1,1),('h',v0,a0,a1,-1),('h',v1,a0,a1,1)]:
            n=max(2,int((s1-s0)/STEP)+1); runs=[]
            for i in range(n):
                t0=s0+(s1-s0)*i/n; t1=s0+(s1-s0)*(i+1)/n; mid=(t0+t1)/2
                probe=(c+sgn*0.02,mid) if orient=='v' else (mid,c+sgn*0.02)
                nb=room_at(probe,exclude=rid); key=None
                if nb is not None:
                    th=thick(unit,nb[1],rid,nb[0],typ,nb[2])
                    if th is not None: key=(nb[0],th)
                if runs and runs[-1][0]==key: runs[-1][2]=t1
                else: runs.append([key,t0,t1])
            for key,t0,t1 in runs:
                if key is None or t1-t0<0.04: continue
                segs.append((round(c,4),round(t0,4),round(t1,4),orient,key[1]))
def merge(segs):
    out=[]
    for orient in ('v','h'):
        for t in sorted(set(s[4] for s in segs)):
            ss=sorted([s for s in segs if s[3]==orient and s[4]==t],key=lambda s:(s[0],s[1]))
            cur=None
            for s in ss:
                if cur and abs(s[0]-cur[0])<1e-6 and s[1]<=cur[2]+1e-6:
                    cur=(cur[0],cur[1],max(cur[2],s[2]),orient,t)
                else:
                    if cur: out.append(cur)
                    cur=s
            if cur: out.append(cur)
    return out
segs=merge(segs)
walls=[]
for c,a,b,orient,t in segs:
    path=[[c,a],[c,b]] if orient=='v' else [[a,c],[b,c]]
    walls.append({"path":[[round(float(x),2) for x in W(p)] for p in path],"thickness":t})
for typ,poly in CORES:
    ring=poly.buffer(0.10,join_style=2)
    for rng in ([ring] if ring.geom_type=='Polygon' else list(ring.geoms)):
        path=[[round(float(x),2) for x in W(L(np.array(c)))] for c in rng.exterior.coords]
        walls.append({"path":path,"thickness":0.20})

def assign_labels(walls):
    faces,solids=build(walls)
    labels=[]; info=[]
    for f in faces:
        rp=f.representative_point(); loc=L(np.array(rp.coords[0])); hit=None
        for rid,unit,typ,rects in ROOMS:
            for r in rects:
                if r[0]-1e-6<=loc[0]<=r[2]+1e-6 and r[1]-1e-6<=loc[1]<=r[3]+1e-6:
                    hit=(rid,unit,typ);break
            if hit:break
        if hit is None: info.append((None,f.area,loc)); continue
        labels.append({"at":[round(float(x),2) for x in rp.coords[0]],"type":hit[2],**({"unit":hit[1]} if hit[1] is not None else {})})
        info.append((hit,f.area,loc))
    return labels,faces,info,solids

if __name__=="__main__":
    labels,faces,info,solids=assign_labels(walls)
    print("rooms",len(ROOMS),"walls",len(walls),"faces",len(faces))
    per={}
    for hit,a,loc in info:
        if hit is None: print("  UNLAB %.2f at (%.2f,%.2f)"%(a,loc[0],loc[1])); continue
        per.setdefault(hit[1],[]).append((hit[0],hit[2],a))
    tgt={0:100,1:101,2:111,3:111,4:76,5:77}
    tot=0
    for k in sorted(per,key=lambda x:(x is None,x)):
        s=sum(a for _,t,a in per[k] if t!="balcony"); tot+=s if k is not None else 0
        print(" unit",k,"net %.2f"%s,"tgt",tgt.get(k),[(t,round(a,1)) for _,t,a in per[k]])
    print("TOTAL net %.1f"%tot)
    print("coverage %.4f"%((sum(f.area for f in faces)+solids.intersection(OUT).area)/OUT.area))
    json.dump({"facade":FACADE,"walls":walls,"labels":labels},open("/home/agent/work/_gen.json","w"))
