import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

TH = 39.35
data = json.load(open('/home/agent/work/input.json'))

def g(p):
    q = affinity.rotate(Point(p), TH, origin=(0,0))
    return [round(q.x,2), round(q.y,2)]

W = []
def wall(pts, t):
    W.append({"path":[g(p) for p in pts], "thickness":t})

# demising / corridor / core
wall([(18.55,-4.35),(18.55,6.50)], 0.2)
wall([(5.50,-0.55),(18.55,-0.55)], 0.1)
wall([(5.50,1.05),(15.58,1.05)], 0.1)
wall([(7.95,-0.55),(7.95,1.05)], 0.1)
wall([(15.87,6.50),(15.87,1.93),(15.58,1.93),(15.58,0.87)], 0.2)
# unit 0
wall([(5.50,2.65),(9.35,2.65)], 0.1)
wall([(9.35,2.65),(11.05,2.65)], 0.0)
wall([(11.05,2.65),(13.35,2.65)], 0.1)
wall([(9.35,2.65),(9.35,6.50)], 0.1)
wall([(8.25,1.05),(8.25,2.65)], 0.1)
wall([(11.05,1.05),(11.05,2.65)], 0.1)
wall([(13.35,1.05),(13.35,2.65)], 0.1)
# unit 1
wall([(5.50,-1.65),(13.65,-1.65)], 0.1)
wall([(9.85,-4.39),(9.85,-1.65)], 0.1)
wall([(13.65,-4.35),(13.65,-1.65)], 0.1)
wall([(13.65,-1.65),(13.65,-0.55)], 0.0)
# unit 2
wall([(18.55,2.25),(25.60,2.25)], 0.1)
wall([(21.95,2.25),(21.95,6.50)], 0.1)
wall([(18.55,0.85),(20.95,0.85)], 0.1)
wall([(20.95,0.85),(20.95,2.25)], 0.1)
wall([(23.15,-0.15),(23.15,2.25)], 0.0)
wall([(23.15,-0.15),(25.60,-0.15)], 0.1)

L = []
def lab(p, t, u=None):
    d = {"at": g(p), "type": t}
    if u is not None: d["unit"] = u
    L.append(d)

lab((7.50,4.50),"bedroom",0)
lab((6.90,1.85),"kitchen",0)
lab((9.60,1.85),"corridor",0)
lab((12.20,1.85),"bathroom",0)
lab((12.50,4.50),"living",0)

lab((7.50,-3.00),"kitchen",1)
lab((11.70,-3.00),"bedroom",1)
lab((16.00,-2.50),"living",1)
lab((10.00,-1.10),"corridor",1)
lab((6.80,0.25),"bathroom",1)

lab((20.20,4.30),"bedroom",2)
lab((23.70,4.30),"bedroom",2)
lab((19.70,1.55),"bathroom",2)
lab((24.30,1.00),"kitchen",2)
lab((21.50,-2.50),"living",2)

lab((12.00,0.25),"corridor")

D = []
def door(p,w,k):
    D.append({"at":g(p),"width":w,"kind":k})

door((9.60,1.05),0.95,"entrance")
door((8.80,2.65),0.80,"room")
door((8.25,1.85),0.80,"room")
door((11.05,1.85),0.80,"room")

door((16.50,-0.55),0.95,"entrance")
door((11.50,-1.65),0.80,"room")
door((8.50,-1.65),0.80,"room")
door((6.80,-0.55),0.80,"room")

door((18.55,0.25),0.95,"entrance")
door((21.40,2.25),0.80,"room")
door((22.60,2.25),0.80,"room")
door((19.70,0.85),0.80,"room")

out = {"facade":0.3,"walls":W,"labels":L,"doors":D}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('walls',len(W),'labels',len(L),'doors',len(D))
