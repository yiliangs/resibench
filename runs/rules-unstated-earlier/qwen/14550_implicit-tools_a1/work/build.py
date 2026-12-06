import json

W = []
NOSNAP = set()
def w(path, t, nosnap=None):
    W.append({"path": [[round(x,2), round(y,2)] for x,y in path], "thickness": t})
    if nosnap:
        for e in nosnap: NOSNAP.add((len(W)-1, e))

# main demising walls
w([(7.8,0.62),(7.8,7.9)], 0.15)
w([(8.43,9.2),(8.43,14.3),(8.0,14.3),(8.0,21.28)], 0.15)
w([(0.62,7.9),(7.8,7.9)], 0.12)
w([(4.6,7.9),(4.6,9.2)], 0.12)
w([(4.6,9.2),(9.68,9.2),(9.68,9.48)], 0.12, nosnap=["end"])
w([(7.8,7.9),(18.8,7.9)], 0.12)
w([(18.8,1.2),(18.8,19.9)], 0.15)
w([(8.0,16.7),(18.8,16.7)], 0.12)

# unit 0
w([(4.2,0.62),(4.2,7.9)], 0.1)
w([(0.62,4.2),(4.2,4.2)], 0.1)
w([(4.2,3.2),(7.8,3.2)], 0.1)
w([(6.0,3.2),(6.0,7.9)], 0.1)
w([(6.0,5.5),(7.8,5.5)], 0.1)
# unit 1
w([(4.2,7.9),(4.2,12.0)], 0.1)
w([(0.62,12.0),(4.2,12.0)], 0.1)
w([(0.62,15.8),(4.2,15.8)], 0.1)
w([(4.2,12.0),(4.2,17.0)], 0.1)
w([(6.2,12.0),(6.2,17.0)], 0.1)
w([(6.2,12.0),(8.43,12.0)], 0.1)
w([(6.2,13.8),(8.43,13.8)], 0.1)
w([(4.2,17.0),(8.0,17.0)], 0.1)
w([(4.2,17.0),(4.2,19.25)], 0.1)
# unit 2
w([(7.8,4.5),(13.8,4.5)], 0.1)
w([(10.8,1.2),(10.8,4.5)], 0.1)
w([(13.8,1.2),(13.8,4.5)], 0.1)
w([(9.8,4.5),(9.8,7.9)], 0.1)
w([(13.8,4.5),(13.8,7.9)], 0.1)
w([(13.8,4.5),(18.8,4.5)], 0.0)
# unit 3
w([(21.0,5.0),(21.0,12.0)], 0.1)
w([(21.0,15.0),(21.0,19.7)], 0.1)
w([(21.0,12.0),(21.0,15.0)], 0.0)
w([(18.8,5.0),(24.4,5.0)], 0.1)
w([(21.0,8.5),(24.5,8.5)], 0.1)
w([(18.8,12.0),(24.55,12.0)], 0.1)
w([(18.8,15.0),(21.0,15.0)], 0.1)
w([(18.8,17.5),(21.0,17.5)], 0.1)
w([(20.6,1.25),(20.6,3.3)], 0.1)
w([(18.8,3.3),(20.6,3.3)], 0.1)
# unit 4
w([(10.8,16.7),(10.8,21.3)], 0.1)
w([(13.8,16.7),(13.8,21.5)], 0.1)
w([(10.8,18.0),(13.8,18.0)], 0.1)
w([(12.3,18.0),(12.3,20.2)], 0.1)
w([(10.8,20.2),(12.3,20.2)], 0.1)

L = []
def l(at, t, u=None):
    d = {"at": at, "type": t}
    if u is not None: d["unit"] = u
    L.append(d)

l([2.4,2.3],"living",0); l([2.4,6.0],"bedroom",0); l([6.0,1.8],"kitchen",0)
l([5.1,5.5],"corridor",0); l([6.9,6.7],"bathroom",0); l([6.9,4.3],"storeroom",0)

l([2.3,10.0],"living",1); l([2.3,13.9],"bedroom",1); l([2.3,17.6],"bedroom",1)
l([6.0,18.2],"kitchen",1); l([5.2,10.5],"corridor",1); l([7.0,15.2],"bathroom",1)
l([7.0,12.9],"storeroom",1)

l([9.3,2.7],"bedroom",2); l([12.3,2.7],"bedroom",2); l([16.2,2.7],"living",2)
l([16.2,6.2],"kitchen",2); l([11.8,6.2],"corridor",2); l([8.8,6.2],"bathroom",2)

l([19.9,8.5],"corridor",3); l([19.9,13.5],"kitchen",3); l([19.9,16.2],"bathroom",3)
l([19.9,18.6],"storeroom",3); l([22.8,3.0],"bedroom",3); l([19.6,2.3],"bathroom",3)
l([22.8,6.7],"bedroom",3); l([22.8,10.2],"bedroom",3); l([22.8,16.0],"living",3)

l([9.3,19.0],"bedroom",4); l([16.2,19.0],"living",4); l([12.3,17.2],"corridor",4)
l([11.5,19.1],"bathroom",4); l([13.0,19.7],"kitchen",4)

l([12.0,8.6],"corridor")

D = []
def d(at, width, kind):
    D.append({"at": at, "width": width, "kind": kind})

d([5.2,7.9],0.95,"entrance"); d([6.0,9.2],0.95,"entrance"); d([11.8,7.9],0.95,"entrance")
d([18.8,9.5],0.95,"entrance"); d([13.0,16.7],0.95,"entrance")
# u0
d([4.2,3.7],0.8,"room"); d([4.2,5.5],0.8,"room"); d([5.1,3.2],0.8,"room")
d([6.0,6.6],0.8,"room"); d([6.0,4.3],0.8,"room")
# u1
d([4.2,10.5],0.8,"room"); d([4.2,13.5],0.8,"room"); d([4.2,16.4],0.8,"room")
d([6.2,15.2],0.8,"room"); d([6.2,12.9],0.8,"room"); d([5.2,17.0],0.8,"room")
# u2
d([10.3,4.5],0.8,"room"); d([12.3,4.5],0.8,"room"); d([9.8,6.2],0.8,"room"); d([13.8,6.2],0.8,"room")
# u3
d([21.0,10.2],0.8,"room"); d([21.0,6.7],0.8,"room"); d([19.8,5.0],0.8,"room")
d([19.8,12.0],0.8,"room"); d([21.0,16.2],0.8,"room"); d([21.0,18.6],0.8,"room")
d([19.6,3.3],0.8,"room")
# u4
d([10.8,17.2],0.8,"room"); d([13.8,17.2],0.8,"room"); d([11.5,18.0],0.8,"room"); d([13.0,18.0],0.8,"room")

from shapely.geometry import Polygon, LineString, Point
from check import plate

FAC = 0.3
interior = plate.buffer(-FAC, join_style=2)
solids = [LineString(x["path"]).buffer(x["thickness"]/2, cap_style=2, join_style=2)
          if x["thickness"] > 0 else None for x in W]

def snap_end(path, i, idx):
    n = len(path)
    if i < 0: i += n
    if (idx, "start" if i == 0 else "end") in NOSNAP:
        return path[i]
    p = Point(path[i])
    if not interior.covers(p):
        return path[i]
    if any(s is not None and j != idx and s.distance(p) < 0.03 for j, s in enumerate(solids)):
        return path[i]
    q = path[i-1] if i == n-1 else path[i+1]
    dx, dy = path[i][0]-q[0], path[i][1]-q[1]
    L = (dx*dx+dy*dy)**0.5
    ux, uy = dx/L, dy/L
    ray = LineString([path[i], [path[i][0]+ux*40, path[i][1]+uy*40]])
    inter = ray.intersection(plate.boundary)
    if inter.is_empty:
        return path[i]
    pts = [inter] if inter.geom_type == "Point" else list(inter.geoms)
    pt = min(pts, key=lambda g: g.distance(p))
    return [round(pt.x-ux*0.12, 2), round(pt.y-uy*0.12, 2)]

for idx, wall in enumerate(W):
    if wall["thickness"] <= 0:
        continue
    path = [list(p) for p in wall["path"]]
    path[0] = snap_end(path, 0, idx)
    path[-1] = snap_end(path, len(path)-1, idx)
    wall["path"] = path

json.dump({"facade":0.3,"walls":W,"labels":L,"doors":D}, open("layout.json","w"), indent=1)
print("written", len(W), "walls", len(L), "labels", len(D), "doors")
