import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
O=[[1.73, 10.64], [1.87, 10.82], [3.65, 13.21], [5.32, 12.21], [9.42, 17.69], [9.98, 18.45], [8.53, 19.79], [10.43, 22.32], [10.58, 22.52], [12.14, 24.6], [12.48, 25.07], [12.9, 24.82], [14.1, 24.1], [14.74, 24.95], [18.83, 30.42], [18.82, 30.42], [17.34, 31.69], [19.13, 34.08], [19.2, 34.18], [20.97, 36.54], [22.62, 35.55], [22.86, 35.87], [31.7, 29.26], [31.71, 29.27], [31.97, 29.08], [29.5, 25.78], [29.25, 25.97], [29.24, 25.97], [29.14, 26.05], [28.79, 26.32], [26.25, 22.92], [24.79, 20.97], [20.83, 15.68], [20.43, 15.13], [16.01, 9.21], [15.02, 7.89], [14.58, 7.3], [12.01, 3.87], [12.73, 3.34], [12.59, 3.16], [12.6, 3.14], [10.45, 0.26], [10.44, 0.26], [10.25, 0.0], [3.64, 4.95], [1.48, 6.56], [1.47, 6.55], [1.22, 6.73], [1.42, 7.0], [0.96, 7.43], [0.0, 8.32]]
CORES=[[[11.09, 11.76], [15.21, 8.68], [13.87, 6.89], [9.75, 9.97]],[[25.08, 21.89], [20.93, 24.99], [22.3, 26.82], [26.45, 23.71]]]
a=math.atan2(29.08,31.97-10.25); c,s=math.cos(a),math.sin(a)
def G(p):
    u,v=p; return [round(10.25+u*c-v*s,2), round(u*s+v*c,2)]
M=36.3
FAC=0.3
walls=[];labels=[];doors=[]
def W(path,t,mir=False):
    if mir: path=[(M-u,v) for u,v in path]
    walls.append({"path":[G(p) for p in path],"thickness":t})
def L(p,typ,unit=None,mir=False):
    if mir: p=(M-p[0],p[1])
    d={"at":G(p),"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)
def D(p,w,kind="room",mir=False):
    if mir: p=(M-p[0],p[1])
    doors.append({"at":G(p),"width":w,"kind":kind})

def half(mir, uB, uA, uC, sW, sE):
    # sW: stair wall centre on B side, sE: stair wall centre on C side (in un-mirrored frame)
    T=0.25
    W([(sW,1.05),(sW,6.1)],T,mir)
    W([(sE,1.05),(sE,5.5)],T,mir)
    W([(3.6,6.1),(sW,6.1)],0.2,mir)
    W([(sE,5.5),(15.0,5.5)],0.2,mir)
    W([(0.15,8.8),(3.6,8.8),(3.6,7.6),(7.3,7.6),(7.3,7.9),(10.3,7.9),(10.3,7.3),(15.0,7.3)],0.2,mir)
    W([(3.6,3.8),(3.6,7.6)],0.2,mir)
    W([(15.0,5.5),(15.0,12.2)],0.2,mir)
    # B
    W([(0.15,3.8),(sW,3.8)],0.1,mir)
    W([(5.0,1.05),(5.0,3.8)],0,mir)
    W([(5.4,3.8),(5.4,6.1)],0.1,mir)
    L((2.0,2.0),"living",uB,mir); L((6.2,2.5),"kitchen",uB,mir)
    L((2.0,6.0),"bedroom",uB,mir); L((4.5,4.9),"corridor",uB,mir); L((6.4,4.9),"bathroom",uB,mir)
    D((4.5,6.1),1.0,"entrance",mir); D((4.5,3.8),0.9,"room",mir); D((3.6,5.0),0.8,"room",mir); D((5.4,5.0),0.8,"room",mir)
    # A
    W([(5.0,7.6),(5.0,13.04)],0,mir)
    W([(7.3,7.9),(7.3,11.11)],0.1,mir)
    W([(9.2,9.1),(9.2,11.11)],0.1,mir)
    W([(9.2,9.1),(11.6,9.1)],0.1,mir)
    W([(11.6,7.3),(11.6,11.11)],0.1,mir)
    W([(7.3,9.9),(9.2,9.9)],0.1,mir)
    L((2.5,10.5),"living",uA,mir); L((6.2,9.5),"kitchen",uA,mir)
    L((8.2,8.8),"corridor",uA,mir); L((8.2,10.45),"storeroom",uA,mir)
    L((10.4,10.0),"bathroom",uA,mir); L((13.3,9.3),"bedroom",uA,mir)
    D((8.3,7.9),1.0,"entrance",mir); D((7.3,8.6),0.9,"room",mir); D((10.4,9.1),0.8,"room",mir)
    D((11.6,8.4),0.8,"room",mir); D((8.25,9.9),0.7,"room",mir)
    # C
    W([(14.6,1.05),(14.6,3.8)],0,mir)
    W([(14.6,3.8),(18.15,3.8)],0.1,mir)
    W([(14.6,3.8),(14.6,5.5)],0.1,mir)
    W([(16.3,3.8),(16.3,7.7)],0.1,mir)
    W([(16.3,6.6),(18.15,6.6)],0.1,mir)
    W([(15.0,7.7),(18.15,7.7)],0.1,mir)
    L((12.3,3.6),"living",uC,mir); L((16.3,2.5),"kitchen",uC,mir)
    L((15.6,5.0),"corridor",uC,mir); L((17.2,5.2),"bathroom",uC,mir)
    L((17.2,7.15),"storeroom",uC,mir); L((16.6,10.0),"bedroom",uC,mir)
    D((15.0,6.4),0.9,"entrance",mir); D((14.6,4.6),0.9,"room",mir); D((16.3,5.2),0.8,"room",mir)
    D((16.3,7.15),0.7,"room",mir); D((15.7,7.7),0.8,"room",mir)
    L((6.0,6.85),"corridor",None,mir)

half(False,1,0,2, 7.69-0.125, 9.92+0.125)
half(True,5,3,4, M-(28.7+0.125), M-(26.41-0.125))
W([(18.15,1.05),(18.15,13.07)],0.25)
out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
