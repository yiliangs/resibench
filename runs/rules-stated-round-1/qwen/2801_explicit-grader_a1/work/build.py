import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from geom import DATA, to_global, to_local

FACADE = 0.42
TI = 0.16      # internal partitions
TD = 0.30      # demising
TS = 0.25      # stair walls
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]
ol_loc = Polygon([to_local(p) for p in DATA['outline']])

def hspan(v):
    inter = ol_loc.intersection(LineString([(-5, v), (20, v)]))
    if inter.is_empty: return None
    xs = []
    for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]):
        xs += [p[0] for p in g.coords]
    return min(xs), max(xs)

walls, labels, doors = [], [], []
def W(path, t): walls.append((path, t))
def L(u, v, t, un=None): labels.append((u, v, t, un))
def D(u, v, w, k): doors.append((u, v, w, k))
def hw(v, u0, u1, t): W([(u0, v), (u1, v)], t)

# demising centres / faces
D01, D12, D23 = 13.328, 24.26, 35.178
f0t, f1b = D01 - TD/2, D01 + TD/2
f1t, f2b = D12 - 0.125, D12 + 0.125
f2t, f3b = D23 - TD/2, D23 + TD/2
# stair wall centres (offset OUTSIDE the core so door points are clear of it)
SA_S, SA_N, SA_W = 12.03, 14.62, 9.34   # core u9.375-14.507, v12.065-14.580
SB_S, SB_N, SB_W = 33.87, 36.46, 9.38   # core u9.411-14.534, v33.912-36.424
e0t = SA_S - TS/2; e1b = SA_N + TS/2
e2t = SB_S - TS/2; e3b = SB_N + TS/2
ueA = SA_W - TS/2; ueB = SB_W - TS/2
BOT, TOP = 2.62, 45.87

s, e = hspan(D01); hw(D01, s+0.03, 9.38, TD)
s, e = hspan(D12); hw(D12, s+0.03, 5.70, 0.25); hw(D12, 7.68, e-0.03, 0.25)
W([(5.70,23.957),(7.68,23.957),(7.68,24.570),(5.70,24.570),(5.70,23.957)], 0.15)
s, e = hspan(D23); hw(D23, s+0.03, 9.41, TD)
hw(SA_S, 9.28, 14.60, TS); hw(SA_N, 9.28, 14.60, TS); W([(SA_W, e0t),(SA_W, e1b)], TS)
hw(SB_S, 9.31, 14.60, TS); hw(SB_N, 9.31, 14.60, TS); W([(SB_W, e2t),(SB_W, e3b)], TS)
W([(5.68,2.40),(5.68,2.80),(7.63,2.80),(7.63,2.40)], 0.15)
W([(5.75,46.10),(5.75,45.70),(7.66,45.70),(7.66,46.10)], 0.16)

UNITS = [
 dict(i=0, v0=BOT, vt=f0t, He=e0t-BOT, ue=ueA, mirror=True,  ent=SA_S, vb=2.30, vc=D01),
 dict(i=1, v0=f1b, vt=f1t, He=f1t-e1b, ue=ueA, mirror=False, ent=SA_N, vb=D01,  vc=D12),
 dict(i=2, v0=f2b, vt=f2t, He=e2t-f2b, ue=ueB, mirror=True,  ent=SB_S, vb=D12,  vc=D23),
 dict(i=3, v0=f3b, vt=TOP, He=TOP-e3b, ue=ueB, mirror=False, ent=SB_N, vb=D23,  vc=46.10),
]
for p in UNITS: p['H'] = p['vt'] - p['v0']
BALC = {1:(16.94,21.12,18.6), 2:(27.41,31.58,29.5), 3:(38.81,42.97,40.6)}
W4 = 11.00

def build_unit(p):
    i, v0, H, ue, mir = p['i'], p['v0'], p['H'], p['ue'], p['mirror']
    nt = H - p['He']
    def Y(y): return v0 + (H - y if mir else y)
    def yr(a, b):
        x, y = Y(a), Y(b); return min(x,y), max(x,y)
    def hrow(y, u0, u1, t):
        v = Y(y)
        if u0=='W': u0 = hspan(v)[0]+0.03
        if u1=='E': u1 = hspan(v)[1]-0.03
        W([(u0,v),(u1,v)], t)
    def lab(u,y,t): L(u,Y(y),t,i)
    def dr(u,y,w,k='room'): D(u,Y(y),w,k)
    vb, vc = p['vb'], p['vc']
    W([(5.30,vb),(5.30,vc)], TI)
    a=Y(2.70); b=vc if not mir else vb; W([(6.70,min(a,b)),(6.70,max(a,b))], TI)
    a=p['ent']; b=Y(2.70); W([(ue,min(a,b)),(ue,max(a,b))], TI)
    a=Y(6.40); b=vc if not mir else vb; W([(ue,min(a,b)),(ue,max(a,b))], TI)
    hrow(3.55,'W',5.30,TI); hrow(7.10,'W',5.30,TI)
    hrow(2.70,6.70,ue,TI)            # hall | living-mid (door below)
    hrow(6.40,6.70,'E',TI)
    hrow(8.55,5.30,6.70,TI); hrow(8.75,ue,'E',TI)
    a,b=yr(6.40,8.75); W([(W4,a),(W4,b)], TI)
    D(11.30,p['ent'],1.00,'entrance')
    dr(5.30,1.30,0.85); dr(5.30,5.30,0.85); dr(5.30,8.00,0.85)
    dr(6.70,7.50,0.85)
    dr(ue,(nt+2.70)/2,1.00)
    dr(7.90,2.70,1.20)               # hall | living-mid
    dr(10.10,6.40,0.85)              # bath1 from living
    dr(W4,7.60,0.80)                 # WC from bath1
    dr(ue,9.60,0.80); dr(6.00,8.55,0.80)
    lab(3.10,1.775,'bedroom'); lab(3.10,5.325,'bedroom'); lab(3.10,(7.10+H)/2,'bedroom')
    lab(6.00,5.60,'corridor')
    lab(11.60,(nt+6.40)/2,'living')
    lab(7.95,(6.40+H)/2,'kitchen')
    lab(10.10,7.575,'bathroom'); lab(12.20,7.575,'bathroom')
    lab(11.60,(8.75+H)/2,'storeroom'); lab(6.00,(8.55+H)/2,'storeroom')
    if i in BALC:
        n0,n1,dv = BALC[i]
        W([(0.65,n0-0.15),(0.65,n1+0.15)],0.15); D(0.65,dv,0.80,'room'); L(-0.10,(n0+n1)/2,'balcony',i)

for p in UNITS: build_unit(p)

def g(pt):
    x,y = to_global(pt); return [round(x,2),round(y,2)]
out = {'facade':FACADE,
 'walls':[{'path':[g(q) for q in pa],'thickness':t} for pa,t in walls],
 'labels':[{'at':g((u,v)),'type':t,**({'unit':un} if un is not None else {})} for u,v,t,un in labels],
 'doors':[{'at':g((u,v)),'width':w,'kind':k} for u,v,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ---- self-check with doors cut ----
fac = outline.difference(outline.buffer(-FACADE))
solids, zlines = [], []
for pa,t in walls:
    gp=[to_global(q) for q in pa]
    if t>0: solids.append(LineString(gp).buffer(t/2,cap_style=2,join_style=2))
    else: zlines.append(LineString(gp))
wu = unary_union(solids)
free = outline.difference(fac).difference(wu).difference(unary_union(cores))
for zl in zlines:
    parts=[]
    for poly in (free.geoms if hasattr(free,'geoms') else [free]):
        if poly.intersects(zl):
            try: parts+=list(split(poly,zl).geoms)
            except Exception: parts.append(poly)
        else: parts.append(poly)
    free=unary_union(parts)
spaces=list(free.geoms) if hasattr(free,'geoms') else [free]
ua={i:0.0 for i in range(4)}; ur={i:[] for i in range(4)}; unl=0.0
for sp in spaces:
    hit=None
    for u,v,t,un in labels:
        if sp.contains(Point(to_global((u,v)))): hit=(t,un);break
    if hit is None:
        unl+=sp.area
        if sp.area>0.3:
            c=sp.centroid; print('  UNLABELED %.2f at %s'%(sp.area,tuple(round(x,2) for x in to_local((c.x,c.y)))))
    else:
        t,un=hit
        if un is not None:
            if t!='balcony': ua[un]+=sp.area
            ur[un].append((t,round(sp.area,2)))
for i in range(4): print('unit',i,'net %.1f'%ua[i],sorted(ur[i]))
print('unlabeled %.2f  coverage %.1f%%'%(unl,100*(outline.area-unl)/outline.area))
for u,v,t,un in labels:
    if not any(sp.contains(Point(to_global((u,v)))) for sp in spaces):
        print('  LABEL BAD:',t,un,(round(u,2),round(v,2)))
