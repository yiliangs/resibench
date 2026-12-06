import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split

inp = json.load(open('/home/agent/work/input.json'))
N = math.sqrt(1.01)
def to_st(x,y): return ((x-0.1*y)/N, (0.1*x+y)/N)
def to_xy(s,t): return ((s+0.1*t)/N, (t-0.1*s)/N)

outline = Polygon(inp['outline'])
F = 0.30
inner = outline.buffer(-F, join_style=2, mitre_limit=10)
cores = [Polygon(c['polygon']['exterior'], c['polygon'].get('holes',[])) for c in inp['cores']]
core_union = unary_union(cores)

sL, sR = -0.16, 35.17
tS, tH0, tH1, tN = 4.92, 7.80, 9.23, 13.13
sW1, sE1, tS1 = 7.579, 9.747, 9.233
sW2, sE2, tS2 = 25.268, 27.439, 9.218

p = float(sys.argv[1]) if len(sys.argv)>1 else 10.10
q = float(sys.argv[2]) if len(sys.argv)>2 else 18.60
TI = float(sys.argv[3]) if len(sys.argv)>3 else 0.08
TI3 = float(sys.argv[4]) if len(sys.argv)>4 else 0.20
TD = 0.20

walls=[]; labels=[]; doors=[]
def add(pts,th): walls.append(([to_xy(s,t) for s,t in pts],th))
def hw(s1,s2,t,th):
    if s1<=sL+0.02: s1=-0.45
    if s2>=sR-0.02: s2=35.45
    add([(s1,t),(s2,t)],th)
def vw(s,t1,t2,th):
    if t1<=tS+0.02: t1=4.65
    if t2>=tN-0.02: t2=13.40
    add([(s,t1),(s,t2)],th)
def lab(s,t,typ,u=None): labels.append((s,t,typ,u))
def dr(s,t,w,kind,o): doors.append((s,t,w,kind,o))

# core walls (west/east faces touch units; south faces open onto landings)
vw(sW1,tS1,tN+0.4,TD); vw(sE1,tS1,tN+0.4,TD)
vw(sW2,tS2,tN+0.4,TD); vw(sE2,tS2,tN+0.4,TD)
# landing / demising
vw(sW1,tH0,tS1,TD); vw(sE1,tH0,tS1,TD); hw(sW1,sE1,tH0,TD)
vw(p,tS-0.4,tH0,TD)
vw(q,tS-0.4,tN+0.4,TD)
vw(sW2,tH0,tS2,TD); vw(sE2,tH0,tS2,TD); hw(sW2,sE2,tH0,TD)
vw(sE2,tS-0.4,tH0,TD)
# balconies
for s1,s2,u in [(2.94,6.96,0),(10.27,14.31,1),(20.73,24.73,2),(28.07,32.05,3)]:
    hw(s1,s2,4.77,0.30); lab((s1+s2)/2,4.0,'balcony',u)
# public landings
lab((sW1+sE1)/2,(tH0+tS1)/2,'corridor',None)
lab((sW2+sE2)/2,(tH0+tS2)/2,'corridor',None)

# UNIT 0
b0s2=1.84; b0t2=10.23; A0s2=3.70; C0s2=3.25
vw(b0s2,tH0,b0t2,TI); hw(sL,b0s2,b0t2,TI); hw(b0s2,A0s2,b0t2,TI)
vw(A0s2,tH1,tN,TI); hw(A0s2,sW1,tH1,TI); hw(sL,sW1,tH0,TI)
vw(C0s2,tS,tH0,TI); add([(sW1,tS),(sW1,tH0)],0.0)
lab(1.0,11.7,'bedroom',0); lab(5.6,11.2,'bedroom',0); lab(1.4,6.3,'bedroom',0)
lab(5.3,6.3,'living',0); lab((sW1+p)/2,6.3,'kitchen',0); lab(0.9,9.0,'bathroom',0)
lab(4.7,8.5,'corridor',0)
dr(sW1,8.5,1.0,'entrance','v'); dr(2.7,b0t2,0.85,'room','h'); dr(5.6,tH1,0.85,'room','h')
dr(2.5,tH0,0.85,'room','h'); dr(5.3,tH0,0.85,'room','h'); dr(b0s2,8.5,0.8,'room','v')

# UNIT 1
A1s2=13.00; L1s2=16.80; B1s2=13.50; C1s2=16.85
vw(A1s2,tH1,tN,TI); add([(L1s2,tH1),(L1s2,tN)],0.0)
vw(B1s2,tS,tH0,TI); vw(C1s2,tS,tH0,TI)
hw(sE1,q,tH1,TI); hw(sE1,q,tH0,TI)
lab(11.3,11.2,'bedroom',1); lab(14.9,11.2,'living',1); lab(17.6,11.2,'kitchen',1)
lab(11.8,6.3,'bedroom',1); lab(15.2,6.3,'bedroom',1); lab(17.6,6.3,'bathroom',1)
lab(13.0,8.5,'corridor',1)
dr(sE1,8.5,1.0,'entrance','v'); dr(11.3,tH1,0.85,'room','h'); dr(14.9,tH1,0.85,'room','h')
dr(11.8,tH0,0.85,'room','h'); dr(15.2,tH0,0.85,'room','h'); dr(17.6,tH0,0.8,'room','h')

# UNIT 2
b2s2=q+2.0; b2t2=10.23; A2s2=22.30; L2s2=23.00
vw(b2s2,tH0,b2t2,TI); hw(q,b2s2,b2t2,TI); hw(b2s2,A2s2,b2t2,TI)
vw(A2s2,tH1,tN,TI); hw(A2s2,sW2,tH1,TI); hw(q,sW2,tH0,TI)
vw(L2s2,tS,tH0,TI); add([(sW2,4.90),(sW2,tH0)],0.0)
lab(20.2,11.7,'bedroom',2); lab(23.6,11.2,'bedroom',2); lab(20.7,6.3,'living',2)
lab(24.1,6.3,'kitchen',2); lab(26.3,6.3,'dining',2); lab(q+1.0,9.0,'bathroom',2)
lab(23.0,8.5,'corridor',2)
dr(sW2,8.5,1.0,'entrance','v'); dr(21.2,b2t2,0.85,'room','h'); dr(23.6,tH1,0.85,'room','h')
dr(21.5,tH0,0.85,'room','h'); dr(24.1,tH0,0.85,'room','h'); dr(b2s2,8.5,0.8,'room','v')

# UNIT 3
A3s2=31.30; L3s2=32.20; b3s1=33.17; b3t2=10.23
vw(A3s2,tH1,tN,TI3); vw(b3s1,tH0,b3t2,TI3); hw(b3s1,sR,b3t2,TI3)
hw(sE2,b3s1,tH1,TI3); hw(sE2,sR,tH0,TI3); vw(L3s2,tS,tH0,TI3)
lab(29.3,11.2,'bedroom',3); lab(32.2,11.7,'bedroom',3); lab(29.5,6.3,'living',3)
lab(33.5,6.3,'kitchen',3); lab(34.2,9.0,'bathroom',3); lab(30.0,8.5,'corridor',3)
dr(sE2,8.5,1.0,'entrance','v'); dr(29.3,tH1,0.85,'room','h'); dr(32.2,tH1,0.85,'room','h')
dr(29.5,tH0,0.85,'room','h'); dr(32.69,tH0,0.85,'room','h'); dr(b3s1,8.5,0.8,'room','v')

# ---- measure ----
def band(path,th):
    return LineString(path).buffer(th/2,cap_style=2,join_style=2,mitre_limit=10)
wu = unary_union([band(w,t) for w,t in walls if t>0])
free = inner.difference(wu).difference(core_union)
parts = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for w,t in walls:
    if t==0:
        zl=LineString(w); np=[]
        for g in parts:
            if g.intersects(zl):
                try:
                    sp=split(g,zl)
                    np.extend([x for x in sp.geoms if x.geom_type=='Polygon'])
                except Exception: np.append(g)
            else: np.append(g)
        parts=np
spaces = parts
unit_area={0:0.,1:0.,2:0.,3:0.}; pub=0.; unlabelled=0.
rows=[]
for sp in spaces:
    labs=[(typ,u) for s,t,typ,u in labels if sp.contains(Point(to_xy(s,t)))]
    a=sp.area; rows.append((a,labs))
    if not labs: unlabelled+=a
    for typ,u in labs:
        if u is None: pub+=a
        elif typ!='balcony': unit_area[u]+=a
for a,labs in sorted(rows,key=lambda z:-z[0]):
    print(f'{a:7.3f}  {labs}')
print('NET', {k:round(v,2) for k,v in unit_area.items()}, 'sum', round(sum(unit_area.values()),2))
print('public', round(pub,2), 'unlabelled', round(unlabelled,2))
print('targets 0:68 1:68 2:57 3:58  params p,q,TI,TI3=',p,q,TI,TI3)
