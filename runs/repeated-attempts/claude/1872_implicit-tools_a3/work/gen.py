import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from tr import toL, toG, d
cores=[Polygon(c['polygon']) for c in d['cores']]
# ring rects in local coords
def ringrect(idx_stair, idx_shafts):
    pts=[toL(p) for i in [idx_stair]+idx_shafts for p in d['cores'][i]['polygon']]
    us=[p[0] for p in pts]; vs=[p[1] for p in pts]
    return min(us),max(us),min(vs),max(vs)
T=0.25
from rings import ring
R={'A':dict(w=5.9,e=8.56,b=6.88),'B':dict(w=19.88,wb=19.78,e=22.44,eb=22.51,b=6.63),'C':dict(w=33.77,e=36.38,b=6.88)}
ringpaths=[[list(map(lambda v:round(v,2),p)) for p in ring(k).exterior.coords] for k in 'ABC']
walls=[];labels=[];doors=[]
def W(path,t=0.1): walls.append((path,t))
def Lb(pt,typ,unit=None): labels.append((pt,typ,unit))
def D(pt,w=0.8,kind='room'): doors.append((pt,w,kind))
S=0.15; NM=11.5; NE=12.75
A,B,C=R['A'],R['B'],R['C']
m1=14.16; m2=28.2
# demising
W([(A['w'],S),(A['w'],A['b'])],T)
W([(C['e'],S),(C['e'],C['b'])],T)
W([(m1,S),(m1,NM)],T); W([(m2,S),(m2,NM)],T)
mid=20.63
W([(mid,S),(mid,4.4)],T)
W([(B['wb'],4.4),(mid,4.4)],0.1); W([(mid,4.4),(B['eb'],4.4)],T)
W([(B['wb'],4.4),(B['wb'],B['b'])],0.1); W([(B['eb'],4.4),(B['eb'],B['b'])],T)
Lb((mid,5.5),'bathroom',0); D((B['wb'],5.0),0.8)

def end_unit(f, ring, unit, dir):
    # f: facade u (0 or 42.33); ring: ring wall u ; x distance from facade
    U=lambda x: round(f+dir*x,2)
    xr=abs(ring-f)
    P=lambda x,v:(U(x),v)
    W([P(0.15,5.0),P(xr,5.0)])
    W([P(3.6,5.0),P(3.6,NE)])
    W([P(0.15,8.8),P(3.6,8.8)])
    W([P(3.6,10.4),P(xr,10.4)])
    W([P(3.6,2.8),P(xr,2.8)],0); W([P(3.6,0.15),P(3.6,2.8)],0)
    Lb(P(1.8,3.0),'living',unit); Lb(P(4.7,1.5),'kitchen',unit)
    Lb(P(1.8,6.9),'bedroom',unit); Lb(P(1.8,10.7),'bedroom',unit)
    Lb(P(4.7,7.5),'corridor',unit); Lb(P(4.7,11.5),'bathroom',unit)
    D(P(xr,9.0),1.0,'entrance')
    D(P(3.6,6.9)); D(P(3.6,9.6)); D(P(4.7,10.4)); D(P(4.7,5.0),0.9)

def big_unit(rn, ra, rb, dir, m, unit):
    # rn ring near wall u, ra ring far (annex end), rb ring bottom, m far demising u
    U=lambda s: round(rn+dir*s,2)
    P=lambda s,v:(U(s),v)
    sa=(ra-rn)*dir; sm=(m-rn)*dir
    tot=sm-sa
    b32=sa+tot/3+0.06; b21=sa+2*tot/3
    W([P(sa,4.4),P(sm,4.4)])
    W([P(b32,S),P(b32,4.4)]); W([P(b21,S),P(b21,4.4)])
    swc=sa+1.7
    W([P(swc,4.4),P(swc,rb)])
    hs=b21+0.95; se=1.33
    W([P(se,5.6),P(hs,5.6)]); W([P(se,5.6),P(se,7.6)])
    W([P(hs,4.4),P(hs,7.6)])
    W([P(se,7.6),P(hs,7.6)],0); W([P(hs,7.6),P(sm,7.6)])
    W([P(se,7.6),P(se,NM)],0)
    Lb(P((sa+b32)/2,2.0),'bedroom',unit); Lb(P((b32+b21)/2,2.0),'bedroom',unit); Lb(P((b21+sm)/2,2.0),'bedroom',unit)
    Lb(P((sa+swc)/2,5.6),'bathroom',unit)
    Lb(P((hs+sm)/2,6.0),'bathroom',unit)
    Lb(P((se+hs)/2,6.6),'kitchen',unit)
    Lb(P((se+sm)/2,9.5),'living',unit)
    Lb(P(0.65,9.5),'corridor',unit)
    D(P(0,9.9),1.0,'entrance')
    D(P(swc,5.6)); D(P((swc+b32)/2,4.4)); D(P((b32+b21)/2,4.4)); D(P((b21+hs)/2,4.4)); D(P(hs,5.0))

def small_unit(rn, dir, m, ue, unit, bath_in_mid):
    U=lambda s: round(rn+dir*s,2)
    P=lambda s,v:(U(s),v)
    sm=(m-rn)*dir; sx=(ue-rn)*dir  # sx negative: extension under stair
    W([P(0,4.4),P(sm,4.4)])
    bd=sm-2.0-0.5- (sm-2.0-0.5-sx)/2*0+0  # placeholder
    bd=(sx+sm)/2+0.05
    W([P(bd,S),P(bd,4.4)])
    sk=sm-2.2; se=1.33
    W([P(sk,4.4),P(sk,7.6)]); W([P(se,5.6),P(sk,5.6)]); W([P(se,5.6),P(se,7.6)])
    W([P(se,7.6),P(sk,7.6)]); W([P(sk,7.6),P(sm,7.6)],0); W([P(se,7.6),P(se,NM)],0)
    Lb(P((sx+bd)/2,2.0),'bedroom',unit); Lb(P((bd+sm)/2,2.0),'bedroom',unit)
    Lb(P((sk+sm)/2,6.0),'kitchen',unit)
    Lb(P((se+sk)/2,6.6),'bathroom' if bath_in_mid else 'storeroom',unit)
    Lb(P((se+sm)/2,9.5),'living',unit); Lb(P(0.65,9.5),'corridor',unit)
    D(P(0,9.5),1.0,'entrance')
    D(P((se+sk)/2,5.6)); D(P((sx+bd)/2 if (sx+bd)/2>0.5 else 0.6,4.4)); D(P((bd+sk)/2,4.4))

end_unit(0.0, A['w'], 2, +1)
end_unit(42.33, C['e'], 4, -1)
big_unit(A['e'], A['w'], A['b'], +1, m1, 1)
big_unit(C['w'], C['e'], C['b'], -1, m2, 5)
small_unit(B['w'], -1, m1, mid, 0, False)
small_unit(B['e'], +1, m2, mid, 3, True)

def g(p): x,y=toG(p); return [round(x,2),round(y,2)]
out={"facade":0.3,
 "walls":[{"path":p,"thickness":T} for p in ringpaths]+[{"path":[g(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=g(pt),type=ty,**({"unit":u} if u is not None else {})) for pt,ty,u in labels],
 "doors":[{"at":g(pt),"width":w,"kind":k} for pt,w,k in doors]}
json.dump(out,open('layout.json','w'))

