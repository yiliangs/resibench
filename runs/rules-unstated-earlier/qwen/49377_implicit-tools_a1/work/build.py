import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, polygonize

d = json.load(open('/home/agent/work/input.json'))
ANG = math.radians(50.0)
U = np.array([math.cos(ANG), math.sin(ANG)]); V = np.array([-math.sin(ANG), math.cos(ANG)])
M = np.array([U, V])
def to_global(p): return M.T @ np.array(p)

FAC=0.30; TD=0.25; TI=0.18; TR=0.10; TH=0.12
walls=[]; labels=[]; doors=[]; zero=[]
def W(path,th):
    if th==0: zero.append(path)
    else: walls.append((path,th))
def L(s,t,ty,u=None): labels.append((s,t,ty,u))
def D(s,t,w,kind,o): doors.append((s,t,w,kind,o))

TS=-8.60; TN=6.30
T_SB=-4.70; T_HN=-2.90; T_WN=-0.24; T_PH=-2.85; T_SA=-5.02; T_SB2=-5.00
def fn(t,th): return t+th/2

# demising / core walls
W([[14.94,-8.60],[14.94,-6.64]],TD)
W([[14.69,-6.59],[16.74,-6.59]],0.10)
W([[14.81,-6.54],[14.81,6.30]],TD)
W([[22.01,-8.60],[22.01,6.30]],TD)
W([[29.20,-8.60],[29.20,6.30]],TD)
W([[36.41,-8.60],[36.41,-6.65]],TD)
W([[36.21,-6.575],[38.22,-6.575]],0.15)
W([[36.33,-6.50],[36.33,6.30]],TD)
W([[43.48,-8.60],[43.48,6.30]],TD)
W([[14.81,T_SA],[22.01,T_SA]],TH); D(15.80,T_SA,1.00,'room','h')
W([[36.33,T_SB2],[43.48,T_SB2]],TH); D(37.30,T_SB2,1.00,'room','h')
W([[14.81,T_PH],[22.01,T_PH]],TD); D(18.40,T_PH,1.00,'entrance','h')
W([[36.33,T_PH],[43.48,T_PH]],TD); D(39.90,T_PH,1.00,'entrance','h')
D(14.81,-4.00,1.00,'entrance','v'); D(22.01,-4.00,1.00,'entrance','v')
D(36.33,-4.00,1.00,'entrance','v'); D(43.48,-4.00,1.00,'entrance','v')

shafts=[(12.82,13.10,-2.79,-0.36),(14.95,15.14,-2.69,-0.32),(23.85,24.11,-2.76,-0.31),
        (31.06,31.31,-2.77,-0.31),(36.44,36.59,-2.72,-0.31),(45.42,45.68,-2.75,-0.35)]
for sw,se,ts,tn in shafts:
    W([[sw-0.05,ts-0.05],[sw-0.05,tn+0.05]],TR); W([[se+0.05,ts-0.05],[se+0.05,tn+0.05]],TR)
    W([[sw-0.05,ts-0.05],[se+0.05,ts-0.05]],TR); W([[sw-0.05,tn+0.05],[se+0.05,tn+0.05]],TR)

def bands(a,b,open_span):
    W([[a,T_SB],[b,T_SB]],TI)
    W([[a,T_HN],[b,T_HN]],TI)
    ox0,ox1=open_span
    if ox0>a: W([[a,T_WN],[ox0,T_WN]],TI)
    if ox1<b: W([[ox1,T_WN],[b,T_WN]],TI)
    W([[ox0,T_WN],[ox1,T_WN]],0.0)

# UNIT 0
a,b=7.45,14.69; bands(a,b,(a,10.60))
W([[11.20,TS],[11.20,T_SB]],TI); W([[9.00,T_SB],[9.00,T_HN]],TI)
W([[10.60,T_HN],[10.60,T_WN]],TI); W([[12.72,T_HN],[12.72,T_WN]],TI); W([[13.20,T_HN],[13.20,T_WN]],TI)
W([[11.60,1.80],[11.60,TN]],TI); W([[11.60,1.80],[b,1.80]],TI)
L(9.5,-6.5,'bedroom',0); L(12.9,-6.5,'bedroom',0)
L(11.5,-3.8,'corridor',0); L(8.35,-3.8,'storeroom',0)
L(9.2,-1.55,'kitchen',0); L(11.6,-1.55,'bathroom',0); L(13.95,-1.55,'bathroom',0)
L(9.7,3.0,'living',0); L(13.1,4.0,'bedroom',0)
D(9.8,T_SB,0.85,'room','h'); D(12.2,T_SB,0.85,'room','h')
D(9.2,T_HN,0.85,'room','h'); D(11.6,T_HN,0.85,'room','h'); D(13.95,T_HN,0.85,'room','h')
D(9.00,-3.80,0.80,'room','v'); D(13.0,1.80,0.85,'room','h')
W([[6.20,T_HN],[7.45,T_HN]],TI)   # extend hall north wall into SW niche (niche is indoor)

# UNIT 2
a,b=22.13,29.08; bands(a,b,(26.30,b))
W([[25.50,TS],[25.50,T_SB]],TI); W([[27.90,T_SB],[27.90,T_HN]],TI)
W([[23.75,T_HN],[23.75,T_WN]],TI); W([[24.21,T_HN],[24.21,T_WN]],TI); W([[26.30,T_HN],[26.30,T_WN]],TI)
W([[25.30,1.80],[25.30,TN]],TI); W([[a,1.80],[25.30,1.80]],TI)
L(23.8,-6.5,'bedroom',2); L(27.3,-6.5,'bedroom',2)
L(25.0,-3.8,'corridor',2); L(28.5,-3.8,'storeroom',2)
L(22.9,-1.55,'bathroom',2); L(25.25,-1.55,'bathroom',2); L(27.7,-1.55,'kitchen',2)
L(27.2,3.0,'living',2); L(23.7,4.0,'bedroom',2)
D(24.5,T_SB,0.85,'room','h'); D(26.6,T_SB,0.85,'room','h')
D(22.9,T_HN,0.85,'room','h'); D(25.25,T_HN,0.85,'room','h'); D(27.7,T_HN,0.85,'room','h')
D(27.90,-3.80,0.80,'room','v'); D(23.7,1.80,0.85,'room','h')

# UNIT 3
a,b=29.32,36.21; bands(a,b,(33.50,b))
W([[32.70,TS],[32.70,T_SB]],TI); W([[30.50,T_SB],[30.50,T_HN]],TI)
W([[30.96,T_HN],[30.96,T_WN]],TI); W([[31.41,T_HN],[31.41,T_WN]],TI); W([[33.50,T_HN],[33.50,T_WN]],TI)
W([[32.40,1.80],[32.40,TN]],TI); W([[a,1.80],[32.40,1.80]],TI)
L(31.0,-6.5,'bedroom',3); L(34.4,-6.5,'bedroom',3)
L(33.0,-3.8,'corridor',3); L(29.9,-3.8,'storeroom',3)
L(30.1,-1.55,'bathroom',3); L(32.45,-1.55,'bathroom',3); L(34.9,-1.55,'kitchen',3)
L(34.3,3.0,'living',3); L(30.8,4.0,'bedroom',3)
D(31.5,T_SB,0.85,'room','h'); D(33.8,T_SB,0.85,'room','h')
D(30.1,T_HN,0.85,'room','h'); D(32.45,T_HN,0.85,'room','h'); D(34.9,T_HN,0.85,'room','h')
D(30.50,-3.80,0.80,'room','v'); D(30.8,1.80,0.85,'room','h')

# UNIT 5 (3.5)
a,b=43.60,50.87; bands(a,b,(47.87,b))
W([[47.06,TS],[47.06,T_SB]],TI); W([[49.00,TS],[49.00,T_SB]],TI); W([[49.00,T_SB],[49.00,T_HN]],TI)
W([[47.87,T_HN],[47.87,T_WN]],TI); W([[46.80,T_WN],[46.80,TN]],TI)
L(45.3,-6.5,'bedroom',5); L(48.0,-6.5,'storeroom',5); L(49.8,-6.5,'bathroom',5)
L(46.3,-3.8,'corridor',5); L(49.8,-3.8,'storeroom',5)
L(44.4,-1.55,'bathroom',5); L(46.8,-1.55,'bathroom',5); L(49.2,-1.55,'kitchen',5)
L(45.2,3.0,'bedroom',5); L(48.7,3.0,'living',5)
D(45.3,T_SB,0.85,'room','h'); D(48.0,T_SB,0.80,'room','h'); D(49.8,T_SB,0.80,'room','h')
D(44.4,T_HN,0.85,'room','h'); D(46.8,T_HN,0.85,'room','h'); D(49.2,T_HN,0.85,'room','h')
D(49.00,-3.80,0.80,'room','v'); D(46.80,3.00,0.85,'room','v')
W([[50.87,-4.42],[50.87,0.01]],0.15); D(50.87,-1.50,0.90,'room','v'); L(51.6,-2.2,'balcony',5)

# UNIT 1 (2.5)
a,b=14.93,21.89; t1s=fn(T_PH,TD)
W([[a,-0.25],[b,-0.25]],TI)
W([[15.29,-0.25],[15.29,t1s]],TI); W([[17.35,-0.25],[17.35,t1s]],TI); W([[19.00,-0.25],[19.00,t1s]],TI)
W([[18.20,-0.25],[18.20,TN]],TI); W([[a,1.60],[18.20,1.60]],TI)
L(16.6,3.8,'bedroom',1); L(20.0,3.0,'living',1)
L(16.3,-1.5,'bathroom',1); L(18.2,-1.5,'corridor',1); L(20.4,-1.5,'kitchen',1); L(16.6,0.7,'storeroom',1)
D(17.35,-1.50,0.85,'room','v'); D(19.00,-1.50,0.85,'room','v')
D(18.60,-0.25,0.85,'room','h'); D(17.80,-0.25,0.80,'room','h'); D(18.20,3.00,0.85,'room','v')

# UNIT 4 (2.5)
a,b=36.45,43.36
W([[a,-0.25],[b,-0.25]],TI)
W([[36.74,-0.25],[36.74,t1s]],TI); W([[38.80,-0.25],[38.80,t1s]],TI); W([[40.45,-0.25],[40.45,t1s]],TI)
W([[39.65,-0.25],[39.65,TN]],TI); W([[a,1.60],[39.65,1.60]],TI)
L(38.0,3.8,'bedroom',4); L(41.5,3.0,'living',4)
L(37.7,-1.5,'bathroom',4); L(39.6,-1.5,'corridor',4); L(41.9,-1.5,'kitchen',4); L(38.0,0.7,'storeroom',4)
D(38.80,-1.50,0.85,'room','v'); D(40.45,-1.50,0.85,'room','v')
D(39.90,-0.25,0.85,'room','h'); D(39.20,-0.25,0.80,'room','h'); D(39.65,3.00,0.85,'room','v')

L(18.4,-4.0,'corridor',None); L(39.9,-4.0,'corridor',None)

# ---------- build ----------
def gp(path): return [tuple(np.round(to_global(p),2)) for p in path]
def ext(path,th):
    # extend straight walls slightly so junctions overlap after 2-dec rounding
    if th==0.10: return path
    if len(path)!=2: return path
    (x0,y0),(x1,y1)=path
    if abs(y0-y1)<1e-9 and abs(y0+6.575)<0.01: return path  # core filler
    if abs(y0-y1)<1e-9:
        return [[min(x0,x1)-0.10,y0],[max(x0,x1)+0.10,y1]]
    if abs(x0-x1)<1e-9:
        return [[x0,min(y0,y1)-0.10],[x1,max(y0,y1)+0.10]]
    return path
outline=Polygon(d['outline'])
facade=outline.difference(outline.buffer(-FAC))
cp=[]
for c in d['cores']:
    p=c['polygon']
    cp.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
cores=unary_union(cp)
wg=[LineString(gp(ext(p,th))).buffer(th/2,cap_style=2,join_style=2) for p,th in walls]
walls_u=unary_union(wg)
free=outline.difference(unary_union([facade,walls_u,cores]))
zl=[LineString(gp(p)) for p in zero]
if zl: free=free.difference(unary_union(zl))
spaces=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>1e-6]
def find(pt):
    for i,s in enumerate(spaces):
        if s.contains(Point(pt)): return i
    return None
lg=[(tuple(np.round(to_global((s,t)),2)),ty,u) for s,t,ty,u in labels]
assign={}; unmatched=[]
for pt,ty,u in lg:
    i=find(pt)
    if i is None: unmatched.append((pt,ty,u))
    else: assign.setdefault(i,[]).append((ty,u))
print('spaces',len(spaces),'unmatched',unmatched)
print('multi', {i:(round(spaces[i].area,2),v) for i,v in assign.items() if len(v)>1})
unlab=[(round(spaces[i].area,3),i,tuple(np.round(M@np.array(spaces[i].centroid.coords[0]),2))) for i in range(len(spaces)) if i not in assign and spaces[i].area>0.05]
print('unlabeled>0.05',sorted(unlab,reverse=True))
net={}; ra={}
for i,v in assign.items():
    ty,u=v[0]
    if ty=='balcony' or u is None: continue
    net[u]=net.get(u,0)+spaces[i].area; ra.setdefault(u,[]).append((ty,round(spaces[i].area,2)))
tg={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(tg):
    print(f'unit{u}: {net.get(u,0):.2f}/{tg[u]} {100*(net.get(u,0)-tg[u])/tg[u]:+.1f}%  {sorted(ra.get(u,[]),key=lambda x:-x[1])}')
print('total',round(sum(net.values()),2),'/',sum(tg.values()))

# ---------- door connectivity check ----------
from shapely.geometry import box as sbox
def door_poly(s,t,w,o):
    if o=='v': lp=sbox(s-0.22,t-w/2,s+0.22,t+w/2)
    else: lp=sbox(s-w/2,t-0.22,s+w/2,t+0.22)
    return Polygon([tuple(to_global(c)) for c in lp.exterior.coords])
cuts=unary_union([door_poly(s,t,w,o) for s,t,w,k,o in doors])
walls_open=walls_u.difference(cuts)
free_all=outline.difference(unary_union([facade,walls_open,cores]))
comps=[g for g in (free_all.geoms if hasattr(free_all,'geoms') else [free_all]) if g.area>0.02]
def comp_of(pt):
    for i,c in enumerate(comps):
        if c.contains(Point(pt)): return i
    return None
# map each label to component
labcomp={}
for (s,t,ty,u) in labels:
    pt=tuple(np.round(to_global((s,t)),2))
    labcomp.setdefault(u,{}).setdefault(ty,[]).append(comp_of(pt))
# each unit should be one component (all rooms connected) and include public hall via entrance
pub_comp=[comp_of(tuple(np.round(to_global((s,t)),2))) for s,t,ty,u in labels if u is None]
print('public hall comps',pub_comp)
for u in sorted(tg):
    cs=set()
    for ty,lst in labcomp.get(u,{}).items():
        for c in lst: cs.add(c)
    print(f'unit{u} comps={cs} connects_pub={bool(cs & set(pub_comp))}')

# ---------- write JSON ----------
out_walls=[{'path':[list(p) for p in gp(ext(p,th))],'thickness':th} for p,th in walls]
out_walls+=[{'path':[list(p) for p in gp(p)],'thickness':0.0} for p in zero]
out_labels=[]
for s,t,ty,u in labels:
    g=tuple(np.round(to_global((s,t)),2))
    o={'at':[float(g[0]),float(g[1])],'type':ty}
    if u is not None: o['unit']=u
    out_labels.append(o)
out_doors=[]
for s,t,w,k,o in doors:
    g=tuple(np.round(to_global((s,t)),2))
    out_doors.append({'at':[float(g[0]),float(g[1])],'width':w,'kind':k})
obj={'facade':FAC,'walls':out_walls,'labels':out_labels,'doors':out_doors}
json.dump(obj,open('/home/agent/work/layout.json','w'))
print('wrote layout.json: walls',len(out_walls),'labels',len(out_labels),'doors',len(out_doors))
