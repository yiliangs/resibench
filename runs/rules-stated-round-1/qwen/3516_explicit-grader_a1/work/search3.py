import json, math, random
from shapely.geometry import Polygon
from shapely.ops import unary_union
from framework import inp, toloc

FAC=0.45
OUT_LOC = Polygon([toloc(p) for p in inp['outline']])
INNER = OUT_LOC.buffer(-FAC)
cores = unary_union([Polygon([toloc(p) for p in c['polygon']]) for c in inp['cores']])
AVAIL = INNER.difference(cores)
def rect(x0,y0,x1,y1): return Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def A(p): return p.intersection(AVAIL).area
L=0.626; B=0.625; T=15.725; R=41.77
sAe=11.068; sAt=8.875; sBe=28.762; sBw=27.391; sBb=6.864; sBl_t=7.472
upper_tab = rect(35.874,T,R,18.83)
lower_tab = rect(35.93,-2.49,R,B)
corr = rect(8.43,sAt,sBe,10.775).union(rect(sBe,9.5,39.121,11.0))
caps={0:94.6,1:126.5,2:70.4,3:94.6,4:94.6}
mins={0:77.4,1:103.5,2:57.6,3:77.4,4:77.4}

def build(p):
    X0,X2,X3,X4=p
    u1 = rect(X4,11.0,39.121,T).union(rect(39.121,11.0,R,T)).union(upper_tab).union(rect(39.121,sBb,R,11.0)).union(rect(39.121,B,R,sBb)).union(rect(X3,B,39.121,sBb)).union(lower_tab)
    u0 = rect(L,B,8.43,sAt).union(rect(6.363,B,sAe,1.287)).union(rect(sAe,B,X2,sAt))
    u4 = rect(L,sAt,8.43,T).union(rect(8.43,sAt,sAe,10.775)).union(rect(8.43,10.775,X0,T))
    u2 = rect(X2,B,sBw,sAt)
    u3 = rect(sBw,B,sBe,sBl_t).union(rect(sBe,B,X3,sBb)).union(rect(X0,10.775,sBw,T)).union(rect(sBw,10.775,sBe,T)).union(rect(sBe,11.0,X4,T))
    return {0:u0,1:u1,2:u2,3:u3,4:u4}

def score(p):
    us=build(p); areas={k:A(v) for k,v in us.items()}
    err=0
    for k in areas:
        net=areas[k]-4.5
        if net>caps[k]: err+=(net-caps[k])**2
        if net<mins[k]: err+=(mins[k]-net)**2
    keys=list(us); ov=0
    for i in range(len(keys)):
        for j in range(i+1,len(keys)):
            ov+=us[keys[i]].intersection(us[keys[j]]).intersection(AVAIL).area
    return err+ov*200, areas, ov

best=None; random.seed(3)
for it in range(60000):
    p=(random.uniform(12,22),random.uniform(15,24),random.uniform(29,38),random.uniform(30,38.5))
    s,areas,ov=score(p)
    if best is None or s<best[0]: best=(s,p,areas,ov)
print("score",round(best[0],2),"ov",round(best[3],2))
print("X0,X2,X3,X4",[round(x,2) for x in best[1]])
print("gross",{k:round(v,1) for k,v in best[2].items()})
print("net",{k:round(v-4.5,1) for k,v in best[2].items()})
us=build(best[1])
cov=unary_union(list(us.values())+[corr]).intersection(AVAIL).area
print("unused",round(AVAIL.area-cov,1),"corr",round(A(corr),1))
