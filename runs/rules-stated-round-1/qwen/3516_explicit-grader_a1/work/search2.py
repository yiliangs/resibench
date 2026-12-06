import json, math, random
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from framework import inp, toloc

FAC=0.35
OUT_LOC = Polygon([toloc(p) for p in inp['outline']])
INNER = OUT_LOC.buffer(-FAC)
CORE_LOC = [Polygon([toloc(p) for p in c['polygon']]) for c in inp['cores']]
cores = unary_union(CORE_LOC)
AVAIL = INNER.difference(cores)
def rect(x0,y0,x1,y1): return Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def A(p): return p.intersection(AVAIL).area

L=0.526; B=0.525; T=15.825; R=41.87
# fixed core faces
sAe=11.068; sAt=8.875; sBe=28.762; sBw=27.391; sBt=9.499; sBb=6.864; sBl_t=7.472
upper_tab = rect(35.874,T,R,18.93)
lower_tab = rect(35.93,-2.59,R,B)

# corridor: H x[8.43,28.762] y[8.875,10.775]; E x[28.762,39.121] y[9.5,11]
corrH = rect(8.43,8.875,sBe,10.775)
corrE = rect(sBe,9.5,39.121,11.0)
corr = corrH.union(corrE)

# targets net: u0 86 u1 115 u2 64 u3 86 u4 86 ; caps *1.1
caps={0:94.6,1:126.5,2:70.4,3:94.6,4:94.6}
mins={0:77.4,1:103.5,2:57.6,3:77.4,4:77.4}

def build(p):
    X0,X2,X3,X4,Y1 = p
    # unit1 = west-south + midSW  (connect via sliver below stairA)
    ws = rect(L,B,8.43,sAt)
    sliver = rect(6.363,B,sAe,1.287)
    u1 = ws.union(sliver).union(rect(sAe,B,X2,sAt))
    # unit0 = west-north + north_mid-west (connect above stairA, corridor H starts x=11.068)
    wn = rect(L,sAt,8.43,T)
    bridge = rect(8.43,sAt,sAe,10.775)
    u0 = wn.union(bridge).union(rect(8.43,10.775,X0,T))
    # unit4 = north_mid-east + stripN + Enorth-west + rsN + upper_tab
    u4 = rect(X0,10.775,sBw,T).union(rect(sBw,10.775,sBe,T)).union(rect(sBe,11.0,X4,T)).union(rect(39.121,11.0,R,T)).union(upper_tab)
    # unit3 = midSE + landstrip + Esouth-west + rsS + lower_tab
    u3 = rect(X2,B,sBw,sAt).union(rect(sBw,B,sBe,sBl_t)).union(rect(sBe,B,X3,sBb)).union(rect(39.121,B,R,sBb)).union(lower_tab)
    # unit2 = Enorth-east + rsM + Esouth-east  (far-east wrap, 2.5 rooms)
    u2 = rect(X4,11.0,39.121,T).union(rect(39.121,sBb,R,11.0)).union(rect(X3,B,39.121,sBb))
    return {0:u0,1:u1,2:u2,3:u3,4:u4}

def score(p):
    us=build(p)
    areas={k:A(v) for k,v in us.items()}
    # gross->net approx subtract internal walls ~4
    err=0
    for k in areas:
        net=areas[k]-4.0
        if net>caps[k]: err+=(net-caps[k])**2
        if net<mins[k]: err+=(mins[k]-net)**2
    # overlap penalty
    keys=list(us)
    ov=0
    for i in range(len(keys)):
        for j in range(i+1,len(keys)):
            ov+=us[keys[i]].intersection(us[keys[j]]).intersection(AVAIL).area
    return err+ov*100, areas, ov

best=None
random.seed(1)
for it in range(40000):
    X0=random.uniform(13,24); X2=random.uniform(15,24); X3=random.uniform(29,38); X4=random.uniform(30,38.5); Y1=8.875
    p=(X0,X2,X3,X4,Y1)
    s,areas,ov=score(p)
    if best is None or s<best[0]:
        best=(s,p,areas,ov)
print("best score",round(best[0],2),"overlap",round(best[3],2))
print("params X0,X2,X3,X4 =",[round(x,2) for x in best[1][:4]])
print("gross areas",{k:round(v,1) for k,v in best[2].items()})
print("net approx",{k:round(v-4,1) for k,v in best[2].items()})
# coverage
us=build(best[1])
covered=unary_union(list(us.values())+[corr]).intersection(AVAIL).area
print("covered avail",round(covered,1),"of",round(AVAIL.area,1),"unused",round(AVAIL.area-covered,1))
