import json

W=[]; L=[]; D=[]
def wall(path,t): W.append({"path":[[round(x,2),round(y,2)] for x,y in path],"thickness":t})
def lab(x,y,t,u=None):
    d={"at":[round(x,2),round(y,2)],"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
def door(x,y,w,k): D.append({"at":[round(x,2),round(y,2)],"width":w,"kind":k})

FAC=0.2
# ===== core walls =====
# stair1
wall([(30.82,8.34),(30.82,11.25)],0.2)
wall([(33.61,8.34),(33.61,12.63)],0.2)
wall([(30.82,8.34),(33.61,8.34)],0.2)
wall([(30.82,12.63),(33.61,12.63)],0.2)
# stair2
wall([(10.87,9.0),(10.87,17.53)],0.2)      # left lower (gallery|unit2)
wall([(10.87,21.43),(10.87,21.63)],0.2)    # left upper stub
wall([(13.63,17.33),(13.63,20.25)],0.2)    # right (unit2)
wall([(10.87,17.33),(13.63,17.33)],0.2)    # bottom
wall([(10.87,21.63),(13.63,21.63)],0.2)    # top
# ===== spine corridor south wall =====
wall([(13.63,20.25),(15.25,20.25),(15.25,18.25),(19.4,18.25),(19.4,16.25),
      (23.7,16.25),(23.7,14.25),(29.37,14.25),(29.37,11.25),(30.82,11.25)],0.2)
lab(17.5,18.95,"corridor")
# ===== gallery =====
wall([(8.77,11.2),(8.77,21.63)],0.2)
wall([(8.77,21.63),(10.87,21.63)],0.2)     # cap
lab(10.0,15.0,"corridor")
# ===== demising =====
wall([(0.8,20.1),(8.77,20.1)],0.2)         # u0/u1
wall([(21.0,11.15),(21.0,16.25)],0.2)      # u2/u3
wall([(32.0,0.2),(32.0,8.34)],0.2)         # u3/u4

# ===== UNIT 0 =====
wall([(5.0,20.1),(5.0,27.15)],0.1)
wall([(0.2,24.0),(5.0,24.0)],0.1)
wall([(5.0,24.0),(10.9,24.0)],0.1)
wall([(7.3,20.1),(7.3,24.0)],0.1)
wall([(7.3,24.0),(7.3,27.15)],0.1)
lab(2.9,22.0,"living",0); lab(2.9,25.5,"bedroom",0)
lab(6.1,22.0,"kitchen",0); lab(8.0,21.0,"corridor",0)
lab(6.1,25.5,"bathroom",0); lab(9.0,25.5,"storeroom",0)
door(8.77,20.6,0.95,"entrance")
door(5.0,22.0,0.8,"room"); door(7.3,22.0,0.8,"room")
door(2.9,24.0,0.8,"room"); door(6.1,24.0,0.8,"room"); door(9.0,24.0,0.8,"room")

# ===== UNIT 1 =====
wall([(0.8,15.3),(8.77,15.3)],0.1)
wall([(4.6,11.75),(4.6,15.3)],0.1)
wall([(7.0,11.2),(7.0,15.3)],0.1)
wall([(7.0,15.3),(7.0,20.1)],0.1)
lab(4.0,17.5,"living",1); lab(8.0,17.5,"corridor",1)
lab(2.7,13.5,"bedroom",1); lab(5.8,13.5,"kitchen",1); lab(7.9,13.5,"bathroom",1)
door(8.77,17.5,0.95,"entrance")
door(7.0,17.5,0.8,"room"); door(2.7,15.3,0.8,"room")
door(5.8,15.3,0.8,"room"); door(7.9,15.3,0.8,"room")

# ===== UNIT 2 =====
wall([(10.87,13.0),(21.0,13.0)],0.1)
wall([(13.95,9.15),(13.95,13.0)],0.1)
wall([(13.95,13.0),(13.95,17.33)],0.1)
wall([(13.63,17.33),(16.65,17.33)],0.1)
wall([(15.3,13.0),(15.3,17.33)],0.1)
wall([(16.65,11.15),(16.65,18.25)],0.1)
lab(12.5,11.0,"bedroom",2); lab(15.2,11.0,"bedroom",2)
lab(12.5,15.0,"kitchen",2); lab(14.5,15.0,"corridor",2)
lab(15.9,15.0,"storeroom",2); lab(18.5,12.0,"bathroom",2)
lab(18.5,15.5,"living",2); lab(14.4,18.8,"corridor",2)
door(14.4,20.25,0.95,"entrance")
door(14.4,17.33,0.8,"room"); door(13.95,15.0,0.8,"room")
door(15.3,15.0,0.8,"room"); door(16.65,15.0,0.8,"room")
door(12.5,13.0,0.8,"room"); door(14.6,13.0,0.8,"room"); door(18.5,13.0,0.8,"room")

# ===== UNIT 3 =====
wall([(21.0,11.15),(25.3,11.15)],0.1)
wall([(23.2,5.15),(23.2,11.15)],0.1)
wall([(25.3,3.25),(25.3,14.25)],0.1)
wall([(25.3,9.8),(32.0,9.8)],0.1)
wall([(28.0,3.25),(28.0,9.8)],0.1)
wall([(28.0,5.8),(32.0,5.8)],0.1)
wall([(30.82,3.25),(30.82,8.34)],0.1)
lab(22.1,8.0,"bedroom",3); lab(24.3,8.0,"bedroom",3)
lab(22.8,12.5,"kitchen",3); lab(27.5,12.0,"living",3)
lab(26.6,6.0,"bedroom",3); lab(29.3,4.5,"bathroom",3)
lab(29.3,7.5,"storeroom",3); lab(31.3,7.0,"corridor",3); lab(31.3,4.5,"storeroom",3)
door(22.5,16.25,0.95,"entrance")
door(22.1,11.15,0.8,"room"); door(24.3,11.15,0.8,"room")
door(25.3,12.5,0.8,"room"); door(26.6,9.8,0.8,"room")
door(29.3,9.8,0.8,"room"); door(29.3,5.8,0.8,"room"); door(28.0,4.5,0.8,"room")
door(30.82,7.0,0.8,"room"); door(31.3,5.8,0.8,"room")

# ===== UNIT 4 =====
wall([(34.3,0.2),(34.3,8.34)],0.1)
wall([(34.3,5.05),(36.75,5.05)],0.1)
wall([(33.61,8.34),(36.75,8.34)],0.1)
wall([(36.7,2.2),(36.7,10.75)],0.1)
wall([(36.7,6.6),(40.83,6.6)],0.1)
lab(33.0,4.0,"bedroom",4); lab(35.5,2.5,"storeroom",4)
lab(35.5,6.5,"bathroom",4); lab(35.0,10.5,"kitchen",4)
lab(38.8,4.3,"living",4); lab(38.8,8.6,"bedroom",4)
door(33.61,10.5,0.95,"entrance")
door(36.7,8.6,0.8,"room"); door(38.8,6.6,0.8,"room")
door(35.5,8.34,0.8,"room"); door(35.5,5.05,0.8,"room")
door(33.9,8.34,0.8,"room"); door(34.3,3.0,0.8,"room")

layout={"facade":FAC,"walls":W,"labels":L,"doors":D}
json.dump(layout,open('/home/agent/work/layout.json','w'),indent=1)
print("wrote",len(W),"walls",len(L),"labels",len(D),"doors")
