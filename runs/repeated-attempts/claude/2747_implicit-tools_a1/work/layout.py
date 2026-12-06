import json, emu, cores
from shapely.geometry import LineString, Point
from tf import to_world
CL=cores.clusters()
BIG=max(CL,key=lambda c:c[1].area)[1]
def hits(line):
    x=BIG.intersection(line)
    return [] if x.is_empty else (list(x.geoms) if hasattr(x,'geoms') else [x])
def bw(v,lo=4.5,hi=8.0):  # west face of blob at v -> ring centre
    g=hits(LineString([(lo,v),(hi,v)])); return round(min(s.bounds[0] for s in g)-0.1,3)
def be(v,lo=8.0,hi=10.0):
    g=hits(LineString([(lo,v),(hi,v)])); return round(max(s.bounds[2] for s in g)+0.1,3)
def bb(u,lo=16,hi=19):  # bottom of stair block
    g=hits(LineString([(u,lo),(u,hi)])); return round(min(s.bounds[1] for s in g)-0.1,3)
def bt(u,lo=19,hi=22):
    g=hits(LineString([(u,lo),(u,hi)])); return round(max(s.bounds[3] for s in g)+0.1,3)

walls=[];labels=[];doors=[]
D=0.2;P=0.1;Z=0
def W(path,t): walls.append({'path':[list(p) for p in path],'thickness':t})
def L(at,typ,unit=None):
    l={'at':list(at),'type':typ}
    if unit is not None: l['unit']=unit
    labels.append(l)
def DR(at,w=0.8,kind='room'): doors.append({'at':list(at),'width':w,'kind':kind})

# core rings
for n,c in CL:
    t=0.2 if c is BIG else 0.1
    r=c.buffer(t/2+0.015,join_style=2,mitre_limit=3).simplify(0.004)
    W(list(r.exterior.coords),t)

# ---------- unit 3 (SW) ----------
u=3
W([(9.0,1.55),(9.0,4.99)],D); W([(9.0,5.26),(9.0,10.88)],D)   # A/B
W([(0.15,10.6),(7.5,10.6),(7.5,10.88)],D)                       # A/unit0
W([(5.6,1.55),(5.6,7.6)],P)
W([(5.6,5.03),(6.68,5.03)],P)
W([(3.7,5.03),(5.6,5.03)],Z); W([(3.7,5.03),(3.7,7.6)],Z)
W([(0.15,7.6),(5.6,7.6)],P)
W([(4.4,7.6),(4.4,10.6)],P)
W([(4.4,8.6),(7.6,8.6)],P)
W([(7.6,8.6),(7.6,10.6)],P)
L((3,3.3),'living',u); L((4.6,6.3),'kitchen',u); L((7.4,3.2),'bedroom',u)
L((2.3,9.2),'bedroom',u); L((5.9,9.6),'bathroom',u); L((8.2,8.0),'corridor',u)
DR((8.3,10.88),0.9,'entrance'); DR((6.15,5.03)); DR((5.6,6.4)); DR((4.4,8.1)); DR((5.9,8.6))

# ---------- unit 0 ----------
u=0
W([(5.2,10.6),(5.2,15.4)],P)
W([(5.2,12.6),(bw(12.6),12.6)],P)
W([(3.4,10.6),(3.4,12.9),(5.2,12.9)],Z)
W([(1.35,15.4),(bw(15.4),15.4)],D)
L((2,13),'living',u); L((4.3,11.9),'kitchen',u); L((6.2,11.7),'corridor',u); L((6.0,14.2),'bathroom',u)
DR((bw(11.55),11.55),0.9,'entrance'); DR((5.2,11.8)); DR((6.0,12.6))

# ---------- unit 2 ----------
u=2
W([(4.0,15.4),(4.0,17.3)],Z)
W([(4.0,17.3),(4.0,19.6),(5.75,19.6)],P)
W([(4.0,17.3),(bw(17.3),17.3)],P)
W([(5.75,17.3),(5.75,19.6)],P)
W([(0.15,20.1),(4.6,20.1)],P)
W([(4.6,19.6),(4.6,23.5)],P)
W([(4.6,21.0),(bw(21.0),21.0)],P)
W([(1.35,23.5),(bw(23.6,4.5,8.5),23.5)],D)
L((2,17.8),'living',u); L((5.3,16.5),'kitchen',u); L((4.9,18.6),'bathroom',u)
L((6.6,18.5),'corridor',u); L((2.5,21.5),'bedroom',u); L((5.0,22.5),'storeroom',u)
DR((bw(18.5),18.5),0.9,'entrance'); DR((6.2,17.3)); DR((5.75,19.17),0.75); DR((4.6,20.6)); DR((5.6,21.0))

# ---------- unit 6 ----------
u=6
W([(4.2,23.5),(4.2,30.8),(6.0,30.8)],P)
W([(0.18,27.0),(4.2,27.0)],P)
W([(0.18,30.5),(4.2,30.5)],P)
W([(4.2,26.1),(bw(26.1),26.1)],P)
W([(1.36,32.6),(4.2,32.6)],Z)
W([(4.2,32.6),(6.0,32.6)],Z)
W([(6.0,36.91),(6.0,28.3),(7.6,28.3),(7.6,27.92)],D)
L((2.3,25.3),'bedroom',u); L((5.0,24.2),'bathroom',u); L((5.0,29.5),'corridor',u)
L((2.3,28.7),'bedroom',u); L((2.5,31.5),'kitchen',u); L((3.8,34.7),'living',u)
DR((bw(26.75),26.75),0.9,'entrance'); DR((5.0,26.1)); DR((4.2,26.6)); DR((4.2,29.0)); DR((5.1,30.8))

# ---------- unit 5 ----------
u=5
W([(be(24.6),24.6),(11.3,24.6),(11.3,26.3),(15.0,26.3)],D)
W([(be(26.3),26.3),(11.3,26.3)],P)
W([(11.3,bt(11.3)),(11.3,24.6)],P)
W([(be(23.0),23.0),(11.3,23.0)],P)
W([(11.3,22.6),(13.0,22.6),(13.0,bt(13.0))],Z)
L((9.7,21.5),'bathroom',u); L((10.1,23.8),'corridor',u); L((9.5,25.5),'storeroom',4)
L((12.1,21.6),'kitchen',u); L((13.0,24.5),'living',u)
DR((be(23.8),23.8),0.9,'entrance'); DR((10.2,23.0)); DR((11.3,23.8)); DR((9.6,26.3))

# ---------- unit 4 ----------
u=4
W([(10.4,26.3),(10.4,33.2),(15.0,33.2)],P)
W([(10.4,29.6),(15.0,29.6)],P)
W([(11.4,33.2),(11.4,38.1)],P)
W([(7.6,28.3),(9.05,28.3),(9.05,31.6)],P)
W([(6.0,29.6),(9.05,29.6)],P)
W([(6.0,31.6),(10.4,31.6)],P)
W([(7.6,31.6),(7.6,33.6),(11.4,33.6)],Z)
L((9.7,27.5),'corridor',u); L((12.6,28),'bedroom',u); L((12.6,31.4),'bedroom',u); L((13.1,35),'bedroom',u)
L((8.5,35),'living',u); L((9.6,32.6),'kitchen',u); L((7.5,30.6),'bathroom',u); L((7.5,29.0),'storeroom',u)
DR((be(26.85),26.85),0.9,'entrance'); DR((10.4,27.9)); DR((10.4,30.6)); DR((11.4,35.0)); DR((9.05,30.6)); DR((9.05,29.0)); DR((9.7,31.6))

# ---------- unit 1 ----------
u=1
W([(9.7,5.1),(10.3,5.1)],P); W([(10.3,5.1),(14.95,5.1)],Z)
W([(10.3,5.1),(10.3,13.75)],P)
W([(10.3,7.5),(14.95,7.5)],P)
W([(10.3,10.8),(14.95,10.8)],P)
W([(10.3,13.75),(14.95,13.75)],P)
W([(be(15.0,8,10.0),15.0),(11.3,15.0)],P)
W([(11.3,13.75),(11.3,bb(11.3))],P)
L((12,3.3),'living',u); L((12.5,6.3),'kitchen',u); L((12.5,9.1),'bedroom',u); L((12.8,12.2),'bedroom',u)
L((13,15.8),'bedroom',u); L((9.7,16.0),'bathroom',u); L((9.7,9.0),'corridor',u)
DR((be(11.8),11.8),0.9,'entrance'); DR((10.3,6.3)); DR((10.3,9.2)); DR((10.3,11.4)); DR((10.2,15.0)); DR((11.3,14.4))

LAY={'facade':0.4,'walls':walls,'labels':labels,'doors':doors}
def world(lay):
    def r(p): q=to_world(p); return [round(q[0],2),round(q[1],2)]
    return {'facade':lay['facade'],
            'walls':[{'path':[r(p) for p in w['path']],'thickness':w['thickness']} for w in lay['walls']],
            'labels':[dict(l,at=r(l['at'])) for l in lay['labels']],
            'doors':[dict(d,at=r(d['at'])) for d in lay['doors']]}
if __name__=='__main__':
    emu.report(LAY); emu.png(LAY,'/home/agent/work/local.png',scale=30)
