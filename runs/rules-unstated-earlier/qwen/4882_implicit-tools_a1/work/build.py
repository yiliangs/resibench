import json
from check import evaluate, door_check

F = 0.3
W, L, D = [], [], []

def wall(path, t=0.1):
    W.append({"path": [[round(x,2),round(y,2)] for x,y in path], "thickness": t})
def lab(x,y,t,u=None):
    d = {"at":[round(x,2),round(y,2)],"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
def door(x,y,w=0.8,k="room"):
    D.append({"at":[round(x,2),round(y,2)],"width":w,"kind":k})

# ---- core / party walls (t=0.2) ----
wall([(3.10,9.01),(7.31,8.75),(12.68,8.42)],0.2)      # W1 S1 bottom
wall([(7.52,12.29),(12.90,11.96)],0.2)                # W2 S1 top
wall([(7.31,8.75),(7.36,9.50)],0.2)                   # W3 S1 west lower
wall([(7.47,11.30),(7.52,12.29)],0.2)                 # W4 S1 west upper
wall([(4.30,28.81),(8.47,28.55),(13.86,28.22)],0.2)   # W5 S2 bottom
wall([(5.90,32.26),(8.68,32.09),(14.07,31.76)],0.2)   # W6 S2 top
wall([(8.47,28.55),(8.51,29.20)],0.2)                 # W7 S2 west lower
wall([(8.58,30.40),(8.68,32.09)],0.2)                 # W8 S2 west upper
wall([(5.70,8.82),(5.70,12.29)],0.2)                  # W9 V1 west
wall([(5.70,12.29),(7.52,12.29)],0.2)                 # W10 V1 north
wall([(5.90,28.71),(5.90,32.26)],0.2)                 # W11 V2 west
wall([(3.60,20.30),(15.50,20.30)],0.2)                # W12 U1|U2

lab(6.60,10.10,"corridor")        # V1 public
lab(7.20,29.80,"corridor")        # V2 public

# ---- shaft enclosure walls (ring centred on shaft boundary) ----
wall([[7.66,2.87],[6.91,2.92],[6.93,3.33],[7.69,3.28],[7.68,3.17],[7.67,3.17],[7.67,3.12],[8.89,3.05],[8.88,2.95],[7.67,3.02],[7.66,2.87]],0.15)
wall([[7.23,11.17],[7.21,10.72],[7.10,10.73],[7.13,11.18],[7.23,11.17]],0.15)
wall([[8.30,31.05],[8.40,31.04],[8.36,30.51],[8.27,30.51],[8.30,31.05]],0.15)

door(6.60,8.79,0.95,"entrance")   # U0 <- V1
door(5.70,11.00,0.95,"entrance")  # U1 <- V1
door(7.00,28.64,0.95,"entrance")  # U2 <- V2
door(7.20,32.18,0.95,"entrance")  # U3 <- V2

# ================= UNIT 0 =================
wall([(4.80,4.30),(4.80,8.95)])
wall([(0.30,4.30),(4.80,4.30)])
wall([(2.50,0.80),(2.50,3.78)])
wall([(6.20,0.60),(6.20,5.50)])
wall([(2.50,4.30),(6.20,4.30)])
wall([(6.20,5.50),(9.00,5.50)])
wall([(9.00,0.50),(9.00,8.70)])
wall([(9.00,6.30),(14.60,6.30)])
wall([(11.40,6.30),(11.40,8.55)])
wall([(12.40,0.35),(12.40,2.60)])
wall([(12.40,2.60),(14.50,2.60)])
lab(2.60,6.50,"bedroom",0)
lab(4.30,2.50,"bedroom",0)
lab(7.50,2.00,"kitchen",0)
lab(11.00,4.00,"living",0)
lab(10.20,7.30,"bathroom",0)
lab(12.90,7.30,"storeroom",0)
lab(6.80,7.00,"corridor",0)
lab(13.40,1.50,"balcony",0)
door(4.80,6.00,0.8)    # bed1 <- hall
door(5.50,4.30,0.8)    # bed2 <- hall
door(7.50,5.50,0.8)    # kitchen <- hall
door(9.00,5.90,0.9)    # living <- hall
door(9.00,4.00,0.9)    # living <- kitchen
door(9.00,7.30,0.8)    # bath <- hall
door(12.50,6.30,0.8)   # storage <- living
door(12.40,1.50,0.8)   # balcony <- living

# ================= UNIT 1 =================
wall([(0.75,13.80),(6.00,13.80)])          # living south
wall([(6.00,13.80),(6.00,17.80)])          # living east
wall([(0.90,17.80),(11.00,17.80)])         # living north / bed1,bath south
wall([(8.20,17.80),(8.20,20.30)])          # bed1 | bath
wall([(11.00,16.40),(11.00,20.30)])        # bed2 west
wall([(11.00,16.40),(15.35,16.40)])        # bed2 south
wall([(11.85,11.95),(11.85,16.40)])        # balcony B1 west
wall([(7.50,12.29),(7.50,14.90)])          # hall | kitchen
wall([(7.50,14.90),(11.85,14.90)])         # kitchen north
wall([(9.00,14.90),(9.00,16.60)])          # hall | storage
wall([(9.00,16.60),(11.00,16.60)])         # storage north
lab(4.50,10.80,"corridor",1)
lab(3.50,15.80,"living",1)
lab(5.80,19.00,"bedroom",1)
lab(13.20,18.30,"bedroom",1)
lab(10.00,13.50,"kitchen",1)
lab(9.60,19.00,"bathroom",1)
lab(10.00,16.00,"storeroom",1)
lab(13.90,14.20,"balcony",1)
door(6.00,15.80,0.8)   # living <- hall
door(6.50,17.80,0.8)   # bed1 <- hall
door(11.00,17.40,0.8)  # bed2 <- hall
door(7.50,13.50,0.8)   # kitchen <- hall
door(8.60,17.80,0.8)   # bath <- hall
door(9.00,16.00,0.8)   # storage <- hall
door(11.85,13.50,0.8)  # balcony <- kitchen

# ================= UNIT 2 =================
wall([(9.00,20.30),(9.00,23.60)])          # bed1 | hall north
wall([(3.70,23.60),(9.80,23.60)])          # bed1 south / bath north
wall([(6.50,23.60),(6.50,28.75)])          # living east
wall([(6.50,25.80),(9.80,25.80)])          # bath | storage
wall([(6.50,27.60),(9.80,27.60)])          # storage | hall
wall([(9.80,23.60),(9.80,27.60)])          # bath/storage | hall
wall([(11.00,20.30),(11.00,23.60)])        # hall north | kitchen
wall([(11.00,23.40),(15.70,23.40)])        # kitchen north / bed2 south / balcony north
wall([(11.50,23.40),(11.50,28.40)])        # hall | bed2
wall([(13.80,20.30),(13.80,23.40)])        # kitchen | balcony B2
lab(5.80,22.00,"bedroom",2)
lab(3.80,25.80,"living",2)
lab(13.60,26.00,"bedroom",2)
lab(12.40,21.80,"kitchen",2)
lab(7.70,24.70,"bathroom",2)
lab(7.70,26.70,"storeroom",2)
lab(10.40,27.90,"corridor",2)
lab(14.90,21.80,"balcony",2)
door(9.00,22.00,0.8)   # bed1 <- hall north
door(6.50,28.00,0.9)   # living <- hall
door(11.50,27.00,0.8)  # bed2 <- hall
door(11.00,22.00,0.8)  # kitchen <- hall north
door(9.80,24.70,0.8)   # bath <- hall
door(9.80,26.70,0.8)   # storage <- hall
door(13.80,21.80,0.8)  # balcony <- kitchen

# ================= UNIT 3 =================
wall([(7.00,32.20),(7.00,37.50)])          # hall west / bed1 east
wall([(2.00,33.60),(7.00,33.60)])          # bed1 south
wall([(2.10,37.50),(9.60,37.50)])          # bed1 north / bed2 south
wall([(9.60,32.00),(9.60,40.15)])          # hall/bath/storage | living/kitchen
wall([(9.60,35.80),(12.50,35.80)])         # storage north
wall([(12.50,35.80),(16.45,35.80)],0.0)    # kitchen open to living
wall([(12.50,31.90),(12.50,35.80)])        # bath/storage | kitchen
wall([(9.60,34.20),(12.50,34.20)])         # bath | storage
wall([(9.80,37.80),(9.80,40.15)])          # balcony B3 west
wall([(14.10,37.80),(14.10,39.95)])        # balcony B3 east
wall([(9.80,37.80),(14.10,37.80)])         # balcony B3 south
lab(5.00,30.50,"storeroom",3)
lab(4.10,35.50,"bedroom",3)
lab(7.00,38.80,"bedroom",3)
lab(14.80,38.50,"living",3)
lab(14.50,34.00,"kitchen",3)
lab(11.00,33.20,"bathroom",3)
lab(11.00,35.00,"storeroom",3)
lab(7.80,34.00,"corridor",3)
lab(11.40,39.00,"balcony",3)
door(7.00,35.50,0.8)   # bed1 <- hall
door(7.00,33.00,0.8)   # pocket storeroom <- hall
door(7.50,37.50,0.8)   # bed2 <- hall
door(9.60,36.80,0.9)   # living <- hall
door(9.60,33.20,0.8)   # bath <- hall
door(9.60,35.00,0.8)   # storage <- hall
door(9.80,38.90,0.8)   # balcony <- living

layout = {"facade":F,"walls":W,"labels":L,"doors":D}
json.dump(layout, open('/home/agent/work/layout.json','w'), indent=1)
evaluate(layout)
