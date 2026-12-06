import json
from check import report, connectivity

W, L, D = [], [], []
def wall(path, t=0.12):
    W.append({"path": [[round(x,2), round(y,2)] for x,y in path], "thickness": t})
def lab(x, y, t, u=None):
    d = {"at": [round(x,2), round(y,2)], "type": t}
    if u is not None: d["unit"] = u
    L.append(d)
def door(x, y, w=0.9, k="room"):
    D.append({"at": [round(x,2), round(y,2)], "width": w, "kind": k})

INP = json.load(open('/home/agent/work/input.json'))
stairS = INP['cores'][6]['polygon']
stairN = INP['cores'][5]['polygon']
def yN_S(x): return 11.95 + (x-4.83)*(0.43/7.35)   # stairS north edge
def yS_S(x): return 9.23 + (x-5.0)*(0.44/7.34)     # stairS south edge
def yS_N(x): return 34.65 + (x-9.23)*(0.34/5.58)   # stairN south edge
def yN_N(x): return 37.14 + (x-9.09)*(0.34/5.57)   # stairN north edge

# ---- core rings ----
wall(stairS + [stairS[0]], 0.2)
wall(stairN + [stairN[0]], 0.2)

# ---- public corridor spine x10.2-11.6 ----
wall([[10.2,yN_S(10.2)],[10.2,yS_N(10.2)]], 0.15)
wall([[11.6,yN_S(11.6)],[11.6,yS_N(11.6)]], 0.15)
lab(10.9, 23.0, "corridor")
# branch
wall([[7.8,33.5],[10.2,33.5]], 0.15)
wall([[7.8,34.7],[9.23,34.7]], 0.15)
wall([[7.8,33.5],[7.8,40.5]], 0.15)
wall([[9.05,37.14],[9.05,40.5]], 0.15)
lab(8.4, 36.0, "corridor")
lab(9.0, 34.1, "corridor")

# ---- shaft embedding ----
wall([[8.75,3.2],[8.75,yS_S(8.75)]], 0.4)          # B
wall([[-0.5,20.45],[8.9,20.45]], 0.15)            # F left
wall([[8.9,20.45],[10.2,20.45]], 0.34)            # F shaft
wall([[-0.5,29.44],[7.6,29.44]], 0.15)            # C left
wall([[7.6,29.44],[9.4,29.44]], 0.4)              # C+G shaft
wall([[9.4,29.44],[10.2,29.44]], 0.15)
wall([[-0.5,31.48],[7.5,31.48]], 0.12)            # D left
wall([[7.5,31.48],[9.3,31.48]], 0.35)             # D+I shaft
wall([[9.3,31.48],[10.2,31.48]], 0.12)
wall([[-0.5,40.5],[7.0,40.5]], 0.15)              # E left
wall([[7.0,40.5],[8.9,40.5]], 0.34)               # E shaft
wall([[8.9,40.5],[9.05,40.5]], 0.15)
wall([[6.63,46.95],[8.24,46.95],[8.24,48.0],[6.63,48.0],[6.63,46.95]], 0.12)  # A ring
wall([[5.88,46.91],[6.63,46.91],[6.63,47.9],[5.88,47.9],[5.88,46.91]], 0.12)  # H ring

# ================= UNIT 0  (SW south) 4.5 / 92 =================
wall([[11.7,-0.5],[11.7,9.5]], 0.15)              # demise 0/4
wall([[0.0,9.5],[5.0,9.5]], 0.15)                 # cap west pocket
wall([[6.0,-0.5],[6.0,yS_S(6.0)]], 0.12)
wall([[-0.5,5.0],[6.0,5.0]], 0.12)
wall([[6.0,3.2],[11.7,3.2]], 0.12)
wall([[8.75,-0.5],[8.75,3.2]], 0.12)
wall([[8.75,6.2],[11.7,6.2]], 0.12)
wall([[10.2,6.2],[10.2,yS_S(10.2)]], 0.12)
lab(3.2,2.5,"living",0)
lab(3.2,7.2,"bedroom",0)
lab(7.4,1.6,"kitchen",0)
lab(7.4,4.7,"corridor",0)
lab(10.2,1.6,"bedroom",0)
lab(10.95,7.8,"bedroom",0)
lab(9.5,7.8,"bathroom",0)
lab(10.2,4.7,"storeroom",0)

# ================= UNIT 4  (SE south) 1.5 / 37 =================
wall([[12.4,-0.5],[12.4,9.6]], 0.15)
wall([[12.4,9.6],[18.0,9.6]], 0.15)
wall([[13.7,9.6],[13.7,10.6]], 0.15)
wall([[12.34,10.6],[13.7,10.6]], 0.15)
wall([[12.4,5.6],[18.0,5.6]], 0.12)
wall([[15.0,5.6],[15.0,9.6]], 0.12)
lab(14.9,2.8,"living",4)
lab(13.7,7.6,"kitchen",4)
lab(16.2,7.6,"bathroom",4)
lab(13.0,10.1,"corridor",4)

# west pocket (public corridor, west of stairS)
wall([[0.0,12.0],[5.0,12.0]], 0.15)
lab(2.5,10.8,"corridor")

# ================= UNIT 5  (west-mid) 3.5 / 65 =================
wall([[6.3,yN_S(6.3)],[6.3,20.45]], 0.12)
wall([[8.3,yN_S(8.3)],[8.3,16.2]], 0.12)
wall([[1.4,16.2],[10.2,16.2]], 0.12)
wall([[8.3,18.5],[10.2,18.5]], 0.12)
wall([[8.3,18.5],[8.3,20.45]], 0.12)
lab(3.8,14.2,"living",5)
lab(3.8,18.2,"bedroom",5)
lab(7.3,14.2,"kitchen",5)
lab(9.3,14.2,"corridor",5)
lab(7.3,17.3,"bedroom",5)
lab(9.3,19.5,"bathroom",5)

# ================= UNIT 2  (west-upper) 4.5 / 101 =================
wall([[-0.5,34.7],[7.8,34.7]], 0.15)              # north main
wall([[5.5,34.7],[5.5,37.3]], 0.12)               # pocket east
wall([[-0.5,37.3],[5.5,37.3]], 0.15)              # pocket north
wall([[6.3,20.45],[6.3,29.44]], 0.12)
wall([[8.3,20.45],[8.3,29.44]], 0.12)
wall([[-0.5,24.8],[10.2,24.8]], 0.12)
wall([[6.3,29.44],[6.3,34.7]], 0.12)
wall([[-0.5,33.0],[6.3,33.0]], 0.12)
lab(4.2,22.7,"living",2)
lab(7.3,22.7,"kitchen",2)
lab(9.3,22.7,"corridor",2)
lab(4.2,27.1,"bedroom",2)
lab(7.3,27.1,"bedroom",2)
lab(9.3,27.1,"bathroom",2)
lab(4.2,30.5,"storeroom",2)
lab(8.2,30.5,"corridor",2)
lab(4.2,32.2,"storeroom",2)
lab(8.2,33.0,"corridor",2)
lab(3.8,36.0,"bedroom",2)
lab(4.4,33.85,"storeroom",2)

# ================= UNIT 1  (east strip) 3.5 / 76 =================
wall([[11.6,12.9],[13.7,12.9],[13.7,11.0],[18.0,11.0]], 0.15)  # south
wall([[11.6,18.5],[18.0,18.5]], 0.12)
wall([[11.6,23.5],[18.0,23.5]], 0.12)
wall([[11.6,28.5],[18.0,28.5]], 0.12)
wall([[11.6,31.6],[18.0,31.6]], 0.12)
wall([[13.6,31.6],[13.6,34.7]], 0.12)
lab(13.4,15.7,"living",1)
lab(13.4,21.0,"bedroom",1)
lab(13.4,26.0,"bedroom",1)
lab(13.4,30.0,"kitchen",1)
lab(12.6,33.1,"bathroom",1)
lab(14.4,33.1,"corridor",1)

# ================= UNIT 3  (NW north) 2.5 / 54 =================
wall([[7.35,40.5],[7.35,49.0]], 0.15)             # demise 3/6 north
wall([[-0.5,43.6],[7.35,43.6]], 0.12)
wall([[4.6,40.5],[4.6,43.6]], 0.12)
lab(6.6,38.0,"living",3)
lab(3.2,42.0,"kitchen",3)
lab(5.8,42.0,"bathroom",3)
lab(4.3,45.2,"bedroom",3)

# ================= UNIT 6  (NE north) 3.5 / 65 =================
wall([[9.05,40.5],[18.0,40.5]], 0.15)
wall([[10.8,40.5],[10.8,49.0]], 0.12)
wall([[7.35,43.8],[18.0,43.8]], 0.12)
wall([[12.6,43.8],[12.6,49.0]], 0.12)
lab(11.8,38.9,"living",6)
lab(9.2,42.1,"kitchen",6)
lab(9.2,45.3,"bedroom",6)
lab(12.6,42.1,"bedroom",6)
lab(11.7,45.3,"bathroom",6)
lab(13.5,45.3,"corridor",6)

# ---- doors ----
# public corridor <-> stairs / branch
door(10.9,yN_S(10.9),1.0,"room")     # spine<->stairS
door(10.9,yS_N(10.9),1.0,"room")     # spine<->stairN
door(10.2,34.1,1.0,"room")           # spine<->branch horiz
door(8.4,34.7,0.9,"room")            # branch horiz<->vertical
door(4.9,10.8,0.9,"room")            # west pocket<->stairS
# entrances
door(7.0,yS_S(7.0),1.0,"entrance")   # unit0
door(12.31,10.1,1.0,"entrance")      # unit4
door(9.3,yN_S(9.3),1.0,"entrance")   # unit5
door(10.2,22.7,1.0,"entrance")       # unit2
door(11.6,30.0,1.0,"entrance")       # unit1
door(7.8,38.0,1.0,"entrance")        # unit3
door(11.5,yN_N(11.5),1.0,"entrance") # unit6
# unit0 rooms
door(6.0,2.5,0.8); door(6.0,7.0,0.8); door(7.4,3.2,0.8); door(10.2,3.2,0.8)
door(8.75,4.7,0.8); door(9.5,6.2,0.8); door(10.95,6.2,0.8)
# unit4 rooms
door(13.0,9.6,0.8); door(13.7,5.6,0.8); door(16.2,5.6,0.8)
# unit5 rooms
door(6.3,14.2,0.8); door(8.3,14.2,0.8); door(3.8,16.2,0.8); door(7.3,16.2,0.8); door(9.3,18.5,0.8)
# unit2 rooms
door(6.3,22.7,0.8); door(8.3,22.7,0.8); door(4.2,24.8,0.8); door(7.3,24.8,0.8); door(9.3,24.8,0.8)
door(4.2,29.44,0.8); door(8.2,29.44,0.8); door(4.2,31.48,0.8); door(4.4,33.0,0.8); door(8.2,31.48,0.8); door(3.8,34.7,0.8)
# unit1 rooms
door(13.4,18.5,0.8); door(13.4,23.5,0.8); door(13.4,28.5,0.8); door(12.6,31.6,0.8); door(14.4,31.6,0.8)
# unit3 rooms
door(3.2,40.5,0.8); door(5.8,40.5,0.8); door(4.3,43.6,0.8)
# unit6 rooms
door(9.2,40.5,0.8); door(12.6,40.5,0.8); door(9.2,43.8,0.8); door(11.7,43.8,0.8); door(13.5,43.8,0.8)

layout = {"facade": 0.28, "walls": W, "labels": L, "doors": D}
json.dump(layout, open('/home/agent/work/layout.json','w'))
spaces = report(layout)
connectivity(layout, spaces)
