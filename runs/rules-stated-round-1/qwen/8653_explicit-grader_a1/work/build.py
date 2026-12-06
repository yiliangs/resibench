import json, math, itertools
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity
data=json.load(open('input.json'))
th=-9.75
c=math.cos(math.radians(th)); s=math.sin(math.radians(th))
def xy(u,v): return (round(c*u - s*v,2), round(s*u + c*v,2))
def rect(u0,v0,u1,v1): return Polygon([xy(u0,v0),xy(u1,v0),xy(u1,v1),xy(u0,v1)])
out=Polygon(data['outline'])
FAC=0.4
R=out.buffer(-FAC)
cores=[]
for core in data['cores']:
    p=core['polygon']
    if isinstance(p,dict): p=p['exterior']
    cores.append(Polygon(p))
CU=unary_union(cores)

# ---- design parameters (uv) ----
P=dict(
 x2=11.0,      # U2 east / U1 south west
 u1w=12.3,     # U1 S1 west
 pw=28.5,      # pocket split (U1 gets 25.89..pw south, U3 gets pw..30.1 south)
 m=36.3,       # U3/U5 cut
 corr_w=9.47, corr_e=46.54, corr_v0=17.83, corr_v1=19.13,
 u4_trim=20.0, # U4 north top trim (unused above)
)
VB=10.2   # south rooms bottom (facade inner ~10.3-10.5; walls extend to 9.8)
VS=14.62  # core south face
VN=17.83  # core north face / corridor south
VT=19.13  # corridor north

def corr_poly(P):
    return rect(P['corr_w'],VN,P['corr_e'],VT)
def unused_polys(P):
    return [rect(43.96,P['u4_trim'],49.0,22.4), rect(49.0,21.0,57.5,22.4)]
def unit_polys(P):
    x2=P['x2']; u1w=P['u1w']; pw=P['pw']; m=P['m']
    U0=rect(-1.5,VS,9.47,22.4)
    U2=rect(-1.5,VB,x2,VS)
    U1=rect(u1w,VB,25.89,VN).union(rect(25.89,VB,pw,VS))
    U3=rect(30.1,VB,m,VN).union(rect(pw,VB,30.1,VS))
    U5=rect(m,VB,43.96,VN)
    U4=rect(43.96,VB,57.5,22.3)
    return {0:U0,1:U1,2:U2,3:U3,4:U4,5:U5}

def netareas(P):
    up=unit_polys(P)
    obs=CU.union(corr_poly(P)).union(unary_union(unused_polys(P)))
    res={}
    for k,p in up.items():
        res[k]=p.intersection(R).difference(obs).area
    return res

if __name__=='__main__':
    na=netareas(P)
    tgt={0:64,1:97,2:47,3:47,4:97,5:47}
    tot=0
    for k in sorted(na):
        print(k, round(na[k],1), 'tgt',tgt[k], 'range',round(0.9*tgt[k],1),round(1.1*tgt[k],1))
        tot+=na[k]
    print('sum gross',round(tot,1))
    corr=rect(P['corr_w'],VN,P['corr_e'],VT).intersection(R).difference(CU).area
    print('corridor',round(corr,1),'budget',round(0.087*596.08,1))
    covered=unary_union(list(unit_polys(P).values())).intersection(R).area
    print('interior',round(R.area,1),'unit-covered',round(covered,1),'cores',round(CU.area,1))
