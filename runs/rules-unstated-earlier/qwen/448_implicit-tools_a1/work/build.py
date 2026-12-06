import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union
from shapely import affinity
from geom import OUT, CORES, DATA
from draw import to_orig, to_design, check, render_png

FAC = 0.3
walls, labels, doors = [], [], []
# clip walls to just inside the facade band so ends land inside it
PD = affinity.rotate(OUT.buffer(-0.15, join_style=2), -16, origin=(0,0))

def R(p):
    q = to_orig(p)
    return [round(q[0],2), round(q[1],2)]
def W(path, t=0.12, clip=True):
    ls = LineString(path)
    if clip:
        inter = ls.intersection(PD)
        if inter.is_empty: return
        if isinstance(inter, MultiLineString):
            inter = max(inter.geoms, key=lambda g: g.length)
        path = list(inter.coords)
    walls.append({'path':[R(p) for p in path], 'thickness':t})
def L(u,v,typ,unit=None):
    d = {'at':R((u,v)), 'type':typ}
    if unit is not None: d['unit']=unit
    labels.append(d)
def D(u,v,w=0.85,kind='room'):
    doors.append({'at':R((u,v)), 'width':w, 'kind':kind})
def core_ring(i, t=0.15, simplify=0.02):
    cd = affinity.rotate(CORES[i], -16, origin=(0,0))
    ring = cd.buffer(t/2).simplify(simplify).exterior.coords
    W([(p[0],p[1]) for p in ring], t, clip=False)

# ================= demising / boundary walls =================
W([(10.5,-2.5),(10.5,7.0)], 0.2)        # unit3 | unit1
W([(10.5,13.4),(10.5,23.0)], 0.2)       # unit2 | unit0
W([(13.0,7.0),(13.0,13.4)], 0.2)        # unit2/3 mid-ext | corridor
W([(4.5,10.2),(13.0,10.2)], 0.2)        # unit2 | unit3
W([(10.5,13.4),(28.0,13.4)], 0.2)       # corridor north
W([(28.0,12.0),(28.0,13.4)], 0.2)       # jog
W([(28.0,12.0),(30.5,12.0)], 0.2)       # corridor | unit4 wing strip
W([(30.45,11.0),(30.45,12.0)], 0.2)     # corridor east at notch
W([(10.5,7.0),(28.0,7.0)], 0.2)         # corridor south
W([(28.0,7.0),(28.0,8.9)], 0.2)         # jog at wing
W([(28.0,8.9),(30.6,8.9)], 0.2)         # corridor | unit5 wing top
W([(21.7,13.4),(21.7,23.0)], 0.2)       # unit0 | unit4
W([(21.6,-2.5),(21.6,7.0)], 0.2)        # unit1 | unit5

# ================= core enclosures =================
core_ring(2, 0.15)
core_ring(0, 0.12)
core_ring(4, 0.12)
core_ring(1, 0.12)
core_ring(3, 0.12)
D(16.90,10.2,1.2,'room')
D(24.46,9.34,1.0,'room')
D(24.44,10.97,1.0,'room')

# ================= public corridor =================
L(14.7,10.2,'corridor')

# ================= unit 2 (2.5, 55) =================
W([(8.7,10.2),(8.7,18.5)], 0.12)
W([(8.7,13.0),(10.5,13.0)], 0.12)
W([(8.7,16.0),(10.5,16.0)], 0.12)
W([(4.5,18.5),(10.5,18.5)], 0.12)
W([(10.5,10.2),(10.5,13.4)], 0.12)
L(6.8,14.0,'living',2)
L(9.6,11.5,'kitchen',2)
L(11.7,11.8,'corridor',2)
L(9.6,14.5,'bathroom',2)
L(9.6,17.0,'storeroom',2)
L(7.5,20.3,'bedroom',2)
D(13.0,11.8,1.0,'entrance')
D(10.5,11.8,0.85)
D(8.7,11.5,0.85)
D(8.7,14.5,0.85)
D(8.7,17.0,0.85)
D(7.5,18.5,0.85)

# ================= unit 3 (2.5, 56) =================
W([(8.7,2.5),(8.7,10.2)], 0.12)
W([(8.7,7.2),(10.5,7.2)], 0.12)
W([(8.7,4.5),(10.5,4.5)], 0.12)
W([(4.5,2.5),(10.5,2.5)], 0.12)
W([(10.5,7.0),(10.5,10.2)], 0.12)
L(6.8,6.0,'living',3)
L(9.6,8.6,'kitchen',3)
L(11.7,8.6,'corridor',3)
L(9.6,5.8,'bathroom',3)
L(9.6,3.5,'storeroom',3)
L(7.5,0.5,'bedroom',3)
D(13.0,8.6,1.0,'entrance')
D(10.5,8.6,0.85)
D(8.7,8.6,0.85)
D(8.7,5.8,0.85)
D(8.7,3.5,0.85)
D(7.5,2.5,0.85)

# ================= unit 0 (3.5, 72) =================
W([(15.0,13.4),(15.0,23.0)], 0.12)
W([(10.5,16.0),(15.0,16.0)], 0)
W([(17.0,13.4),(17.0,15.6)], 0.12)
W([(15.0,17.0),(19.2,17.0)], 0.12)
W([(19.2,13.4),(19.2,23.0)], 0.12)
W([(17.0,15.6),(19.2,15.6)], 0.12)
L(12.7,19.0,'living',0)
L(12.7,14.7,'kitchen',0)
L(16.0,15.0,'corridor',0)
L(18.1,14.5,'bathroom',0)
L(20.4,17.0,'bedroom',0)
L(17.0,18.6,'bedroom',0)
D(16.0,13.4,1.0,'entrance')
D(15.0,16.5,0.85)
D(17.0,14.5,0.85)
D(19.2,16.3,0.85)
D(16.0,17.0,0.85)

# ================= unit 1 (3.5, 73) =================
W([(15.0,-2.5),(15.0,7.0)], 0.12)
W([(10.5,4.0),(15.0,4.0)], 0)
W([(17.0,4.8),(17.0,7.0)], 0.12)
W([(15.0,3.4),(19.2,3.4)], 0.12)
W([(19.2,-2.5),(19.2,7.0)], 0.12)
W([(17.0,4.8),(19.2,4.8)], 0.12)
L(12.7,1.0,'living',1)
L(12.7,5.5,'kitchen',1)
L(16.0,5.5,'corridor',1)
L(18.1,5.9,'bathroom',1)
L(20.4,2.5,'bedroom',1)
L(17.0,1.0,'bedroom',1)
D(16.0,7.0,1.0,'entrance')
D(15.0,5.0,0.85)
D(17.0,5.9,0.85)
D(19.2,4.1,0.85)
D(16.0,3.4,0.85)

# ================= unit 4 (4.5, 101) NE =================
W([(21.7,15.7),(24.5,15.7)], 0.12)
W([(26.5,15.7),(28.0,15.7)], 0.12)
W([(21.7,17.0),(28.0,17.0)], 0.12)
W([(24.5,13.4),(24.5,15.7)], 0.12)
W([(26.5,13.4),(26.5,15.7)], 0.12)
W([(24.7,17.0),(24.7,23.0)], 0.12)
W([(28.0,13.4),(28.0,23.0)], 0.12)
W([(28.0,16.4),(32.0,16.4)], 0)
W([(32.0,16.4),(36.2,16.4)], 0.12)
W([(32.0,12.0),(32.0,16.4)], 0.12)
W([(33.6,16.4),(33.6,23.0)], 0.12)
W([(33.6,18.6),(36.2,18.6)], 0.12)
L(25.5,16.3,'corridor',4)
L(23.2,19.5,'bedroom',4)
L(26.3,19.5,'bedroom',4)
L(23.0,14.5,'kitchen',4)
L(27.2,14.5,'bathroom',4)
L(30.5,18.8,'living',4)
L(30.0,14.7,'dining',4)
L(33.8,14.3,'bedroom',4)
L(34.3,17.3,'bathroom',4)
L(34.2,20.2,'storeroom',4)
D(25.5,13.4,1.0,'entrance')
D(23.0,15.7,0.85)
D(26.5,14.5,0.85)
D(22.8,17.0,0.85)
D(25.5,17.0,0.85)
D(28.0,15.85,0.85)
D(32.0,14.7,0.85)
D(33.6,17.3,0.85)
D(33.6,20.2,0.85)

# ================= unit 5 (4.5, 100) SE =================
W([(21.6,4.0),(28.0,4.0)], 0.12)
W([(21.6,5.3),(24.5,5.3)], 0.12)
W([(26.2,5.3),(28.0,5.3)], 0.12)
W([(24.5,5.3),(24.5,7.0)], 0.12)
W([(26.2,5.3),(26.2,7.0)], 0.12)
W([(24.7,-2.5),(24.7,4.0)], 0.12)
W([(28.0,-2.5),(28.0,7.0)], 0.12)
W([(28.0,3.2),(31.0,3.2)], 0)
W([(31.0,3.2),(36.2,3.2)], 0.12)
W([(31.0,3.2),(31.0,8.9)], 0.12)
W([(31.0,4.7),(36.2,4.7)], 0.12)
W([(33.2,3.2),(33.2,4.7)], 0.12)
L(25.5,4.65,'corridor',5)
L(23.0,1.0,'bedroom',5)
L(26.3,1.0,'bedroom',5)
L(23.0,6.1,'kitchen',5)
L(27.2,6.1,'bathroom',5)
L(31.0,0.8,'living',5)
L(29.5,5.0,'dining',5)
L(33.0,5.8,'bedroom',5)
L(32.0,3.9,'bathroom',5)
L(34.2,3.9,'storeroom',5)
D(25.5,7.0,1.0,'entrance')
D(23.0,5.3,0.85)
D(26.2,6.1,0.85)
D(22.8,4.0,0.85)
D(25.5,4.0,0.85)
D(28.0,4.5,0.85)
D(31.0,5.8,0.85)
D(31.0,3.9,0.85)
D(34.0,3.2,0.85)

def export(fname='/home/agent/work/layout.json'):
    json.dump({'facade':FAC,'walls':walls,'labels':labels,'doors':doors}, open(fname,'w'))

if __name__ == '__main__':
    export()
    spaces,totals,probs = check(FAC, walls, labels, doors)
    render_png(walls,labels,doors,spaces=[(p,lab) for p,lab,n in spaces])
