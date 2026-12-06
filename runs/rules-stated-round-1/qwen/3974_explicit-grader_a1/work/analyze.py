import json, math
from shapely.geometry import Polygon

data = json.loads(open('prompt.md').read().split('```json')[1].split('```')[0]) if False else None
inp = {"floor_id": 3974, "units": 2, "outline": [[4.69, 6.87], [4.28, 10.41], [5.12, 10.51], [4.98, 11.75], [4.25, 11.67], [1.31, 11.33], [1.29, 11.47], [0.45, 11.37], [0.4, 11.8], [0.0, 15.22], [0.87, 15.32], [0.87, 15.33], [0.83, 15.68], [0.84, 15.68], [0.78, 16.28], [0.24, 21.01], [0.25, 21.01], [0.21, 21.31], [3.87, 21.74], [3.88, 21.64], [4.84, 21.75], [5.56, 21.84], [6.81, 21.98], [12.08, 22.6], [12.1, 22.43], [12.11, 22.43], [13.17, 13.31], [13.38, 11.54], [17.01, 11.96], [17.01, 11.94], [17.02, 11.95], [18.22, 1.66], [18.2, 1.66], [18.24, 1.39], [6.32, 0.0], [6.28, 0.35], [6.3, 0.35], [5.53, 6.97]], "plate_area": 263.33, "cores": [{"type": "staircase", "polygon": [[8.05, 10.91], [7.91, 12.15], [7.77, 13.41], [12.73, 13.99], [13.02, 11.5], [12.99, 11.49]]}, {"type": "shaft", "polygon": [[5.95, 21.62], [6.02, 20.99], [5.84, 20.97], [5.77, 21.59]]}, {"type": "shaft", "polygon": [[12.3, 2.62], [12.4, 2.63], [12.58, 1.09], [12.48, 1.08]]}]}

# main direction from bottom edge (6.32,0)->(18.24,1.39)
th = math.atan2(1.39, 11.92)
print("theta deg", math.degrees(th))
c, s = math.cos(th), math.sin(th)
# rotate by -th, origin at (6.32, 0)
ox, oy = 6.32, 0.0
def fwd(p):
    x, y = p[0]-ox, p[1]-oy
    return (round(x*c + y*s, 3), round(-x*s + y*c, 3))
def inv(p):
    u, v = p
    return (round(ox + u*c - v*s, 2), round(oy + u*s + v*c, 2))

poly = Polygon(inp["outline"])
print("area", poly.area)
print("outline rotated:")
for p in inp["outline"]:
    print(p, fwd(p))
for core in inp["cores"]:
    print(core["type"], [fwd(p) for p in core["polygon"]], "area", Polygon(core["polygon"]).area)
# edge lengths and angles
pts = inp["outline"]
tot = 0
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1) % len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    tot += L
    if L > 0.5:
        print(f"edge {a}->{b} len {L:.2f} ang90 {ang:.2f}")
print("perimeter", tot)
