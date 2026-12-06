import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

INP = {"floor_id": 6653, "units": 2, "outline": [[5.95, 26.53], [6.65, 26.87], [9.58, 28.29], [10.6, 26.04], [10.31, 25.9], [8.6, 25.09], [8.73, 24.81], [12.06, 17.79], [12.4, 17.94], [12.65, 18.06], [12.7, 18.08], [12.85, 17.75], [12.81, 17.72], [13.3, 16.69], [13.69, 15.88], [13.91, 15.4], [14.44, 14.29], [14.52, 14.32], [14.67, 14.01], [14.06, 13.73], [15.06, 11.62], [17.81, 12.93], [19.83, 8.67], [19.56, 8.55], [19.59, 8.5], [19.61, 8.45], [19.52, 8.41], [21.15, 4.96], [19.54, 4.26], [17.97, 7.55], [17.78, 7.46], [17.23, 7.2], [18.95, 3.57], [18.85, 3.52], [18.64, 3.42], [11.43, 0.0], [11.41, 0.05], [11.4, 0.05], [9.93, 3.16], [9.37, 2.89], [9.33, 3.0], [9.28, 2.98], [7.77, 6.16], [7.63, 6.46], [8.25, 6.75], [6.16, 11.14], [4.67, 14.28], [4.56, 14.51], [4.41, 14.84], [4.38, 14.89], [4.32, 15.02], [3.67, 16.39], [3.49, 16.77], [2.85, 16.47], [2.77, 16.64], [1.17, 20.03], [1.26, 20.07], [1.22, 20.15], [1.5, 20.28], [0.0, 23.44], [6.06, 26.31]], "plate_area": 251.24,
 "cores": [{"type": "elevator", "polygon": [[6.92, 12.42], [6.3, 13.73], [7.7, 14.4], [8.33, 13.09]]},
           {"type": "staircase", "polygon": {"exterior": [[4.87, 14.65], [8.44, 16.35], [10.32, 12.39], [6.75, 10.69]], "holes": [[[8.55, 13.11], [7.85, 14.6], [7.84, 14.6], [7.79, 14.69], [6.2, 13.94], [5.94, 13.82], [6.66, 12.3], [6.65, 12.29], [6.77, 12.05], [8.62, 12.93], [8.54, 13.11]]]}},
           {"type": "shaft", "polygon": [[4.96, 16.0], [5.3, 15.27], [4.71, 14.99], [4.37, 15.72]]}],
 "programme": [{"unit_index": 0, "rooms": 4.5, "net_area": 89}, {"unit_index": 1, "rooms": 2.5, "net_area": 61}]}

a = (0.90347, 0.42857)   # across width
b = (-0.42857, 0.90347)  # along length

def fwd(p):
    return (p[0]*a[0]+p[1]*a[1], p[0]*b[0]+p[1]*b[1])
def inv(q):
    return (q[0]*a[0]+q[1]*b[0], q[0]*a[1]+q[1]*b[1])

out = Polygon(INP["outline"])
print("plate area", out.area, "perimeter", out.length)
print("outline in (s,t):")
for i,p in enumerate(INP["outline"]):
    s,t = fwd(p)
    print(i, round(s,3), round(t,3))

for c in INP["cores"]:
    pg = c["polygon"]
    if isinstance(pg, dict):
        ext = [fwd(p) for p in pg["exterior"]]
        holes = [[fwd(p) for p in h] for h in pg["holes"]]
        poly = Polygon(ext, holes)
        print(c["type"], "ext", [(round(s,2),round(t,2)) for s,t in ext])
        for h in holes:
            print("  hole", [(round(s,2),round(t,2)) for s,t in h], "area", Polygon(h).area)
    else:
        ext = [fwd(p) for p in pg]
        poly = Polygon(ext)
        print(c["type"], "ext", [(round(s,2),round(t,2)) for s,t in ext])
    print("  area", poly.area, "bounds", [round(v,2) for v in poly.bounds])

# facade band 0.3
band = out.difference(out.buffer(-0.3))
print("facade band 0.3 area", band.area)
core_union = unary_union([Polygon(c["polygon"]["exterior"], c["polygon"]["holes"]) if isinstance(c["polygon"],dict) else Polygon(c["polygon"]) for c in INP["cores"]])
print("core solid area", core_union.area)
inner = out.buffer(-0.3).difference(core_union)
print("inner free area", inner.area)
