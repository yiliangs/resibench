import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, split, polygonize
from geom import OUT, INNER, CORES, DATA, rot, unrot, R, U

AA = math.radians(39.61); OA = (12.85, 0.0)
BB = math.radians(45.55); OB = (29.93, 12.18)
JX = 20.66  # junction line x in frame A

def to_world(pts, frame):
    a, o = (AA, OA) if frame == 'A' else (BB, OB)
    return [unrot(p, a, o) for p in pts]

def wpoly(pts, frame):
    return Polygon(to_world(pts, frame))

# wing half-planes in world
def wing_clip(poly, frame):
    # clip to x_A <= JX (A) or >= JX (B)
    big = 200
    if frame == 'A':
        hp = wpoly([(-big,-big),(JX,-big),(JX,big),(-big,big)], 'A')
    else:
        hp = wpoly([(JX,-big),(big,-big),(big,big),(JX,big)], 'A')
    return poly.intersection(hp)

def spacepoly(pts, frame):
    p = wpoly(pts, frame)
    p = wing_clip(p, frame)
    return p.intersection(INNER)

def rect(frame, x0, y0, x1, y1):
    return spacepoly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)], frame)

# ---------------- unit envelope polygons ----------------
U0 = spacepoly([(-2,12.3),(9.5,12.3),(9.5,15.85),(11.07,15.85),(11.07,26),(-2,26)], 'A')
U1A = spacepoly([(13.9,12.9),(18.0,12.9),(JX,11.35),(JX,26),(13.9,26)], 'A')
U1B = rect('B', -0.5, 12.8, 7.6, 26)
U1 = unary_union([U1A, U1B])
U2 = spacepoly([(11.87,13.7),(26,13.7),(26,26),(10.41,26),(10.41,15.7),(11.87,15.7)], 'B')
U3 = rect('A', -2, -2, 11.5, 10.0)
U4A = spacepoly([(11.5,-2),(JX,-2),(JX,8.55),(18.0,10.0),(11.5,10.0)], 'A')
U4B = rect('B', -0.5, -2, 6.0, 10.0)
U4 = unary_union([U4A, U4B])
U5 = rect('B', 6.0, -2, 26, 10.0)

corrA = rect('A', -2, 10.0, 18.0, 12.3)
corrT = spacepoly([(18.0,10.0),(JX,8.55),(JX,11.35),(18.0,12.9)], 'A')
corrW1 = rect('A', 13.9, 12.3, 18.0, 12.9)
corrB = rect('B', -0.5, 10.0, 26, 12.2)
corrW2 = rect('B', -0.5, 12.2, 7.6, 12.8)
corrW3 = rect('B', 11.87, 12.2, 26, 13.7)
CORR = unary_union([corrA, corrT, corrW1, corrB, corrW2, corrW3])
LOBA = rect('A', 9.5, 12.3, 13.9, 14.31)
LOBB = rect('B', 7.42, 12.2, 11.87, 14.15)

UNITS = [U0, U1, U2, U3, U4, U5]
PUB = [('corridor', CORR), ('corridor', LOBA), ('corridor', LOBB)]

# ---------------- rooms ----------------
# each: (unit, type, frame, rect)
ROOMS = []
def add(u, t, frame, x0, y0, x1, y1):
    ROOMS.append((u, t, rect(frame, x0, y0, x1, y1)))

# Unit 0 (2.5, 73) north-west pocket  (facade at top / west)
add(0,'kitchen','A', -2,12.3, 3.27,17.56)
add(0,'corridor','A', 3.27,12.3, 7.0,16.0)   # hall
add(0,'bathroom','A', 7.0,12.3, 9.5,16.0)
add(0,'living','A', 3.27,16.0, 7.0,21.9)
add(0,'bedroom','A', 7.0,18.5, 11.07,21.9)
add(0,'balcony','A', 3.27,21.9, 11.07,26)
add(0,'bathroom','A', 7.0,16.0, 9.0,18.5)
add(0,'storeroom','A', 9.0,16.0, 11.07,18.5)
# Unit 1 (3.5, 97) middle north, straddles (facade at top)
add(1,'bedroom','A', 13.9,17.5, 17.2,26)
add(1,'bedroom','A', 17.2,17.5, JX,26)
add(1,'bathroom','A', 13.9,11.5, 16.0,17.5)
add(1,'storeroom','A', 16.0,11.5, 17.5,17.5)
add(1,'corridor','A', 17.5,11.5, JX,17.5)   # hall A
add(1,'corridor','B', -0.5,11.5, 4.5,16.8)  # hall B
add(1,'living','B', -0.5,16.8, 7.6,26)
add(1,'kitchen','B', 4.5,11.5, 7.6,16.8)
# Unit 2 (2.5, 72) north-east pocket (facade at top)
add(2,'living','B', 13.5,17.5, 26,26)
add(2,'bedroom','B', 10.41,17.5, 13.5,26)
add(2,'storeroom','B', 10.41,15.7, 11.87,17.5)
add(2,'kitchen','B', 11.87,13.7, 15.0,17.5)
add(2,'corridor','B', 15.0,13.7, 18.5,17.5)  # hall
add(2,'bathroom','B', 18.5,13.7, 26,17.5)
# Unit 3 (3.5, 99) south-west (facade at bottom y=0)
add(3,'living','A', -2,-2, 4.0,6.0)
add(3,'bedroom','A', 4.0,-2, 7.3,6.0)
add(3,'bedroom','A', 7.3,-2, 11.5,6.0)
add(3,'kitchen','A', -2,6.0, 2.5,10.0)
add(3,'corridor','A', 2.5,6.0, 5.5,10.0)  # hall
add(3,'bathroom','A', 5.5,6.0, 8.0,10.0)
add(3,'storeroom','A', 8.0,6.0, 11.5,10.0)
# Unit 4 (5.5, 134) south-middle straddles (facade bottom)
add(4,'living','A', 11.5,-2, 15.6,6.0)
add(4,'bedroom','A', 15.6,-2, 18.2,6.0)
add(4,'bedroom','A', 18.2,-2, JX,6.0)
add(4,'kitchen','A', 11.5,6.0, 14.0,10.0)
add(4,'corridor','A', 14.0,6.0, 16.5,10.0)  # hall A
add(4,'bathroom','A', 16.5,6.0, 18.6,10.0)
add(4,'storeroom','A', 18.6,6.0, JX,10.0)
add(4,'bedroom','B', -0.5,-2, 2.6,6.0)
add(4,'bedroom','B', 2.6,-2, 6.0,6.0)
add(4,'corridor','B', -0.5,6.0, 2.6,10.0)  # hall B
add(4,'bathroom','B', 2.6,6.0, 6.0,10.0)
# Unit 5 (5.5, 133) south-east (facade bottom)
add(5,'living','B', 6.0,-2, 10.5,6.0)
add(5,'bedroom','B', 10.5,-2, 13.4,6.0)
add(5,'bedroom','B', 13.4,-2, 16.3,6.0)
add(5,'bedroom','B', 16.3,-2, 18.6,6.0)
add(5,'bedroom','B', 18.6,-2, 26,6.0)
add(5,'kitchen','B', 6.0,6.0, 8.6,10.0)
add(5,'corridor','B', 8.6,6.0, 11.0,10.0)  # hall
add(5,'bathroom','B', 11.0,6.0, 13.4,10.0)
add(5,'bathroom','B', 13.4,6.0, 15.6,10.0)
add(5,'storeroom','B', 15.6,6.0, 26,10.0)

# clip rooms to unit envelopes
def unit_poly(u):
    return UNITS[u]
ROOM_POLYS = []
for u, t, p in ROOMS:
    ROOM_POLYS.append((u, t, p.intersection(unit_poly(u))))

if __name__ == '__main__':
    # coverage check
    allsp = [p for _,_,p in ROOM_POLYS] + [p for _,p in PUB] + CORES
    cov = unary_union(allsp)
    print('INNER area', round(INNER.area,2))
    print('covered', round(cov.area,2), 'gap', round(INNER.difference(cov).area,2))
    for u in range(6):
        a = sum(p.area for uu,_,p in ROOM_POLYS if uu==u)
        print('unit',u,'gross',round(a,2))
