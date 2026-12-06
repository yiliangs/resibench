import json, math
from shapely.geometry import Polygon, Point
from geo import T, UV, INPUT, CORES, OUTLINE

FACADE = 0.25
INNER = OUTLINE.buffer(-FACADE)
walls, labels, doors = [], [], []

def safe_label(u0, v0, u1, v1):
    rect = Polygon([T(u0,v0), T(u1,v0), T(u1,v1), T(u0,v1)])
    clip = rect.intersection(INNER)
    if clip.is_empty or clip.area < 0.3:
        return T((u0+u1)/2, (v0+v1)/2)
    p = clip.representative_point()
    return (p.x, p.y)

def seg(u1, v1, u2, v2, t):
    walls.append({"path": [[round(x,2) for x in T(u1,v1)], [round(x,2) for x in T(u2,v2)]], "thickness": t})
def R(u0, v0, u1, v1, typ, unit):
    pts = [(u0,v0),(u1,v0),(u1,v1),(u0,v1),(u0,v0)]
    walls.append({"path": [[round(x,2) for x in T(u,v)] for u,v in pts], "thickness": 0.1})
    p = safe_label(u0, v0, u1, v1)
    labels.append({"at": [round(p[0],2), round(p[1],2)], "type": typ, "unit": unit})
def L(u, v, typ, unit=None):
    p = T(u,v); d = {"at": [round(p[0],2), round(p[1],2)], "type": typ}
    if unit is not None: d["unit"] = unit
    labels.append(d)
def D(u, v, width=0.9, kind="room"):
    p = T(u,v); doors.append({"at": [round(p[0],2), round(p[1],2)], "width": width, "kind": kind})
def ring(poly, t=0.15):
    walls.append({"path": [[round(c[0],2), round(c[1],2)] for c in poly.exterior.coords], "thickness": t})

for typ, p in CORES: ring(p, 0.15)

SP_W, SP_E = 8.4, 9.8
# corridor spine + lobbies (public)
seg(11.7, SP_W, 33.7, SP_W, 0.15); seg(11.7, SP_E, 33.7, SP_E, 0.15)
seg(33.7, 6.0, 36.3, 6.0, 0.15); seg(33.7, SP_E, 36.3, SP_E, 0.15); seg(36.3, 6.0, 36.3, SP_E, 0.15)
# north corridor along west facade, u36.3->52, v0.2->1.6
seg(36.3, 1.6, 52.5, 1.6, 0.15); seg(36.3, 0.0, 36.3, 1.6, 0.15)
L(20, 9.1, "corridor"); L(35, 8.0, "corridor"); L(44, 0.9, "corridor")
D(11.7, 9.1, 1.2, "room")   # spine <-> stair1
D(35.0, 6.0, 1.2, "room")   # lobby <-> stair2
D(36.3, 0.9, 1.2, "room")   # north corridor <-> stair2

# ---- SOUTH ----
seg(-1, 9.8, 8.9, 9.8, 0.15); seg(8.9, -1, 8.9, 4.6, 0.15)
# U2 (65)
R(-1,-1, 5.2,1.6, "balcony", 2); R(-1,1.6, 5.2,5.6, "living", 2); R(5.2,-1, 8.9,3.2, "kitchen", 2); R(5.2,3.2, 8.9,5.6, "corridor", 2)
R(-1,5.6, 5.2,9.8, "bedroom", 2); R(5.2,5.6, 8.9,8.0, "bedroom", 2); R(5.2,8.0, 8.9,9.8, "bathroom", 2)
D(8.95,5.0,1.0,"entrance"); D(5.2,4.4,0.8); D(2.5,5.6,0.8); D(7.0,5.6,0.8); D(6.0,8.0,0.7); D(5.2,2.5,0.8); D(2.5,1.6,0.9)
# U5 (53)
R(-1,9.8, 5.5,13.8, "living", 5); R(5.5,9.8, 8.9,12.0, "kitchen", 5); R(5.5,12.0, 8.9,13.8, "corridor", 5)
R(-1,13.8, 5.5,20, "bedroom", 5); R(5.5,13.8, 8.0,20, "bathroom", 5); R(8.0,13.8, 8.9,20, "storeroom", 5)
D(8.95,10.8,1.0,"entrance"); D(5.5,12.9,0.8); D(2.7,13.8,0.8); D(6.7,13.8,0.7); D(8.5,13.8,0.7); D(5.5,10.8,0.8)

# ---- WEST-MID ----
A = 25.5
seg(A, -1, A, SP_W, 0.15)
# U0 (101)
R(8.9,-1, 11.7,4.6, "dining", 0)
R(11.7,-1, 16.0,5.2, "living", 0)
R(16.0,-1, 20.0,3.2, "kitchen", 0); R(20.0,-1, 23.5,3.2, "bathroom", 0); R(23.5,-1, 25.5,3.2, "storeroom", 0)
R(16.0,3.2, 25.5,5.2, "corridor", 0)
R(11.7,5.2, 16.3,8.4, "bedroom", 0); R(16.3,5.2, 20.9,8.4, "bedroom", 0); R(20.9,5.2, 24.0,8.4, "bedroom", 0)
R(24.0,5.2, 25.5,8.4, "corridor", 0)
D(24.8,8.4,1.0,"entrance"); D(24.8,5.2,0.8); D(16.0,4.2,0.8); D(11.7,2.5,0.8); D(13.8,5.2,0.8)
D(18.6,5.2,0.8); D(22.5,5.2,0.8); D(21.7,3.2,0.7); D(24.6,3.2,0.7); D(18.0,3.2,0.8)
# U4 (65, 3.5) west-mid-upper
R(25.5,-1, 29.0,5.0, "living", 4); R(29.0,-1, 31.0,3.0, "kitchen", 4); R(31.0,-1, 33.7,3.0, "bathroom", 4)
R(29.0,3.0, 33.7,5.0, "corridor", 4)
R(25.5,5.0, 29.0,8.4, "bedroom", 4); R(29.0,5.0, 32.0,8.4, "bedroom", 4); R(32.0,5.0, 33.7,8.4, "corridor", 4)
D(32.8,8.4,1.0,"entrance"); D(32.0,6.7,0.8); D(29.0,6.7,0.8); D(27.0,5.0,0.8); D(29.0,2.0,0.8)
D(32.6,3.0,0.7); D(32.8,5.0,0.8)

# ---- EAST-MID : U6 (93) ----
R(8.9,9.8, 16.0,20, "living", 6)
R(16.0,9.8, 33.7,10.7, "corridor", 6)
R(16.0,10.7, 20.0,20, "bedroom", 6); R(20.0,10.7, 24.0,20, "bedroom", 6); R(24.0,10.7, 28.0,20, "bedroom", 6)
R(28.0,10.7, 31.0,20, "kitchen", 6); R(31.0,10.7, 33.7,20, "bathroom", 6)
R(33.7,9.8, 36.3,20, "storeroom", 6)
D(18.0,9.8,1.0,"entrance"); D(16.0,11.5,0.8); D(18.0,10.7,0.8); D(22.0,10.7,0.8); D(26.0,10.7,0.8)
D(29.5,10.7,0.8); D(32.5,10.7,0.7); D(33.7,10.4,0.7)

# ---- NORTH : west corridor v0.2->1.6 ; U1 (101) u36.3->45.5, U4 (65) u45.5->52 ----
C = 45.5
seg(C, 1.6, C, 20, 0.15)
# U1
R(36.3,1.6, 41.0,6.5, "living", 1); R(41.0,1.6, 43.0,6.5, "kitchen", 1); R(43.0,1.6, 45.5,6.5, "bathroom", 1)
R(36.3,6.5, 41.0,20, "bedroom", 1); R(41.0,6.5, 43.5,20, "bedroom", 1); R(43.5,6.5, 45.5,20, "bedroom", 1)
D(38.0,1.6,1.0,"entrance"); D(38.5,6.5,0.8); D(41.0,3.0,0.8); D(43.0,3.0,0.7); D(41.0,8.0,0.8)
D(43.5,8.0,0.8); D(44.3,6.5,0.7)
# U3 (53, 2.5) north-east
R(45.5,1.6, 48.5,6.5, "living", 3); R(48.5,1.6, 52,6.5, "kitchen", 3)
R(45.5,6.5, 48.5,20, "bedroom", 3); R(48.5,6.5, 52,20, "bathroom", 3)
D(47.0,1.6,1.0,"entrance"); D(47.0,6.5,0.8); D(48.5,3.0,0.8); D(48.5,8.0,0.7); D(49.0,6.5,0.7)

out = {"facade": FACADE, "walls": walls, "labels": labels, "doors": doors}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
