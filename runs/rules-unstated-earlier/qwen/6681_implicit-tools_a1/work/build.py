import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize

inp = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(inp['outline'])
CORES = [Polygon(c['polygon']) for c in inp['cores']]
STAIR = CORES[0]

p0 = np.array([0.0, 2.04]); p1 = np.array([16.68, 0.16])
U = (p1-p0)/np.linalg.norm(p1-p0); V = np.array([-U[1], U[0]])
def xy(pt):
    q = p0 + pt[0]*U + pt[1]*V
    return [round(float(q[0]),2), round(float(q[1]),2)]
def raw(pt):
    q = p0 + pt[0]*U + pt[1]*V
    return (float(q[0]), float(q[1]))

FACADE = 0.3
INNER = OUT.buffer(-FACADE, join_style=2)
walls = []; labels = []; doors = []

def extend(p, d, origin=None):
    a = raw(p); b = raw((p[0]+d[0], p[1]+d[1]))
    v = np.array([b[0]-a[0], b[1]-a[1]]); v = v/np.linalg.norm(v)
    o = raw(origin) if origin is not None else a
    ray = LineString([o, (o[0]+40*v[0], o[1]+40*v[1])])
    inter = ray.intersection(OUT.boundary)
    if inter.is_empty: return p
    pts = []
    if inter.geom_type == 'Point': pts=[inter]
    else:
        for g in inter.geoms:
            if g.geom_type=='Point': pts.append(g)
            else: pts += [Point(c) for c in g.coords]
    pts.sort(key=lambda q: -q.distance(Point(o)))
    q = pts[0]
    a2 = (q.x - 0.04*v[0], q.y - 0.04*v[1])   # stay just inside the outline
    dd = np.array(a2) - p0
    return (float(dd@U), float(dd@V))

def W(path, t, e0=False, e1=False):
    path = list(path)
    if e0:
        path[0] = extend(path[0], (path[0][0]-path[1][0], path[0][1]-path[1][1]), path[1])
    if e1:
        path[-1] = extend(path[-1], (path[-1][0]-path[-2][0], path[-1][1]-path[-2][1]), path[-2])
    walls.append((path, t))
def L(pt, typ, unit=None): labels.append((pt, typ, unit))
def D(pt, w, kind): doors.append((pt, w, kind))

# ================= parameters =================
P = dict(
  RW=5.68, RS=5.19, RE=10.45, RNH=8.68, RNV=8.42, RN=10.06,
  CE=12.75,            # corridor east wall
  JOG=4.95, JOGV=3.30, # demising wall jog below JOGV
  T_CORE=0.2, T_DEM=0.25, T_INT=0.2,
  # unit 0
  b1n=3.30, cw=4.25, vw=3.60, vn=4.20, b2n=7.00, ls=11.50, le=7.76, wn=13.46, bw=10.40, stw=10.20,
  # unit 1
  bae=8.66, bbn=3.78, bbe=11.93, he=14.25, hn=6.66, be=14.50, wtn=9.70, kn=13.70,
)
if len(sys.argv)>1: P.update(json.loads(sys.argv[1]))
g = P
RW=g['RW']; RS=g['RS']; RE=g['RE']; RNH=g['RNH']; RNV=g['RNV']; RN=g['RN']; CE=g['CE']
TC=g['T_CORE']; TD=g['T_DEM']; TI=g['T_INT']

# ================= core ring + public corridor =================
W([(RE,6.80),(RE,RNH)], TC)
W([(RNV,6.80),(RNV,RN),(RW,RN),(RW,RS),(RE,RS)], TC)
W([(RE,RS),(CE,RS)], TC)
W([(RNV,RN),(CE,RN)], TC)
W([(CE,RS),(CE,15.34)], TD, e1=True)
W([(g['JOG'],0.30),(g['JOG'],g['JOGV'])], TD, e0=True)
W([(g['JOG'],g['JOGV']),(RW,g['JOGV'])], TD)
W([(RW,g['JOGV']),(RW,RS)], TD)

# ================= unit 0 : west strip + north band =================
b1n=g['b1n']; cw=g['cw']; b2n=g['b2n']; ls=g['ls']; le=g['le']; wn=g['wn']; bw=g['bw']; stw=g['stw']
W([(0.30,b1n),(g['JOG'],b1n)], TI, e0=True)
W([(g['vw'],b1n),(g['vw'],g['vn']),(cw,g['vn']),(cw,ls)], TI)
W([(0.30,b2n),(cw,b2n)], TI, e0=True)
W([(0.30,ls),(CE,ls)], TI, e0=True)
W([(le,ls),(le,wn)], TI)
W([(le,wn),(le,15.34)], 0.0, e1=True)
W([(le,wn),(CE,wn)], TI)
W([(bw,ls),(bw,wn)], TI)
W([(stw,RN),(stw,ls)], TI)

L((2.6,1.8),'bedroom',0); L((2.1,5.2),'bedroom',0); L((2.1,9.3),'bedroom',0)
L((3.6,13.5),'living',0); L((4.95,8.0),'corridor',0)
L((9.0,12.4),'bathroom',0); L((11.4,10.8),'bathroom',0)
L((10.0,14.5),'kitchen',0); L((11.5,12.4),'storeroom',0)

D((9.50,RN),1.0,'entrance')
D((4.10,b1n),0.9,'room'); D((cw,5.40),0.9,'room'); D((cw,9.30),0.9,'room')
D((6.50,ls),0.9,'room'); D((9.00,ls),0.9,'room'); D((stw,10.80),0.9,'room')
D((11.50,wn),0.8,'room')

# ================= unit 1 : south band + east strip =================
bae=g['bae']; bbn=g['bbn']; bbe=g['bbe']; he=g['he']; hn=g['hn']; be=g['be']; wtn=g['wtn']; kn=g['kn']
W([(bae,0.30),(bae,RS)], TI, e0=True)
W([(bae,bbn),(he,bbn)], TI)
W([(bbe,0.30),(bbe,bbn)], TI, e0=True)
W([(he,bbn),(he,hn)], TI)
W([(CE,hn),(be,hn)], TI)
W([(be,hn),(16.47,hn)], 0.0, e1=True)
W([(be,hn),(be,wtn)], TI)
W([(CE,wtn),(be,wtn)], TI)
W([(be,wtn),(16.47,wtn)], 0.0, e1=True)
W([(CE,kn),(16.47,kn)], TI, e1=True)

L((6.8,2.6),'bedroom',1); L((10.3,2.0),'bedroom',1); L((10.5,4.5),'corridor',1)
L((14.5,2.0),'living',1); L((13.4,8.2),'bathroom',1); L((15.6,8.2),'dining',1)
L((14.5,11.5),'kitchen',1); L((14.5,14.6),'storeroom',1)
L((11.60,7.50),'corridor')

D((CE,6.00),1.0,'entrance')
D((bae,4.50),0.9,'room'); D((10.30,bbn),0.9,'room'); D((he,5.20),0.9,'room')
D((13.40,hn),0.9,'room'); D((15.40,kn),0.8,'room')

# ================= emit =================
out = {"facade": FACADE,
       "walls": [{"path":[xy(p) for p in path], "thickness": t} for path,t in walls],
       "labels": [({"at":xy(p),"type":typ} if unit is None else {"at":xy(p),"type":typ,"unit":unit}) for p,typ,unit in labels],
       "doors": [{"at":xy(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ================= checker =================
bands = []; zero = []
for w in out['walls']:
    ls = LineString(w['path'])
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    else: zero.append(ls)
obs = unary_union(bands+CORES)
free = INNER.difference(obs)
merged = unary_union([free.boundary]+zero)
faces = [p for p in polygonize(merged) if free.contains(p.representative_point())]
lab_faces = {}; used = {}
prob = 0
for p,typ,unit in labels:
    q = Point(xy(p))
    hit = [i for i,f in enumerate(faces) if f.contains(q)]
    if len(hit)!=1:
        print('LABEL PROBLEM', typ, unit, xy(p), 'hits', len(hit)); prob+=1; continue
    i = hit[0]
    if i in used: print('DUPLICATE FACE', typ, unit, 'with', used[i]); prob+=1
    used[i]=(typ,unit); lab_faces[i]=(typ,unit)
tot = {}; rows=[]
for i,f in enumerate(faces):
    if i in lab_faces:
        typ,unit = lab_faces[i]
        rows.append((unit if unit is not None else 9, typ, f.area))
        if unit is not None: tot[unit] = tot.get(unit,0)+f.area
    elif f.area>0.25:
        print(f'  UNLABELLED {f.area:6.2f} at {[round(c,2) for c in f.representative_point().coords[0]]}')
for u,t,a in sorted(rows): print(f'  u{u} {t:10s} {a:6.2f}')
for u,pg in enumerate(inp['programme']):
    a = tot.get(u,0)
    print(f'unit {u}: net {a:.2f} target {pg["net_area"]} dev {100*(a-pg["net_area"])/pg["net_area"]:+.1f}%')
print('faces',len(faces),'unused', round(free.area - sum(f.area for i,f in enumerate(faces) if i in lab_faces),2))
for w in out['walls']:
    if w['thickness']<=0: continue
    b = LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
    for c in CORES:
        if b.intersection(c).area > 1e-6: print('CORE INTRUSION', round(b.intersection(c).area,4), w['path'][:2])
    if b.difference(OUT).area > 1e-6: print('OUTSIDE', round(b.difference(OUT).area,4), w['path'][:2])
print('problems', prob)
