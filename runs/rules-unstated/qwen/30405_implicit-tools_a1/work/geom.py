import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

INPUT = {"floor_id": 30405, "units": 4, "outline": [[6.65, 0.0], [6.5, 0.19], [4.04, 3.4], [3.24, 2.8], [3.23, 2.82], [3.19, 2.79], [2.16, 4.39], [1.94, 4.74], [1.92, 4.77], [2.57, 5.27], [0.19, 8.37], [0.18, 8.36], [0.0, 8.6], [6.09, 13.23], [6.12, 13.25], [7.37, 14.2], [8.13, 14.77], [8.99, 15.43], [9.41, 15.75], [14.57, 19.67], [14.58, 19.66], [14.9, 19.9], [15.49, 19.12], [15.85, 18.66], [20.99, 22.59], [21.45, 22.95], [21.65, 23.1], [22.29, 23.59], [24.36, 25.15], [30.41, 29.75], [30.6, 29.49], [30.59, 29.48], [32.87, 26.47], [33.22, 26.75], [33.48, 26.99], [35.15, 25.21], [35.14, 25.2], [35.16, 25.18], [34.63, 24.78], [34.35, 24.56], [36.97, 21.14], [36.8, 21.01], [36.8, 21.0], [34.95, 19.59], [32.45, 17.68], [32.37, 17.63], [32.38, 17.62], [32.29, 17.55], [32.73, 17.0], [33.3, 16.28], [30.29, 14.01], [30.08, 13.85], [28.77, 12.86], [26.8, 11.38], [25.85, 12.62], [25.36, 12.26], [22.08, 9.77], [21.99, 9.89], [21.89, 10.03], [21.12, 11.02], [20.0, 10.19], [17.98, 8.69], [17.99, 8.67], [17.86, 8.58], [18.84, 7.29], [16.1, 5.2], [15.59, 4.81], [15.39, 4.65], [12.31, 2.3], [11.32, 3.59]], "plate_area": 432.13, "cores": [{"type": "staircase", "polygon": [[6.99, 13.53], [8.87, 14.96], [11.89, 11.03], [9.99, 9.57]]}, {"type": "staircase", "polygon": [[24.86, 18.98], [21.9, 22.88], [23.83, 24.36], [26.79, 20.46]]}], "programme": [{"unit_index": 0, "rooms": 4.5, "net_area": 86}, {"unit_index": 1, "rooms": 3.5, "net_area": 74}, {"unit_index": 2, "rooms": 4.5, "net_area": 87}, {"unit_index": 3, "rooms": 3.5, "net_area": 73}]}

U = (0.8, 0.6)   # along bar
V = (-0.6, 0.8)  # across bar

def to_local(p):
    return (p[0]*U[0]+p[1]*U[1], p[0]*V[0]+p[1]*V[1])

def to_global(p):
    return (p[0]*U[0]+p[1]*V[0], p[0]*U[1]+p[1]*V[1])

outline_g = Polygon(INPUT["outline"])
outline = Polygon([to_local(p) for p in INPUT["outline"]])
cores = [Polygon([to_local(p) for p in c["polygon"]]) for c in INPUT["cores"]]

if __name__ == "__main__":
    print("outline area", outline.area)
    print("local outline vertices:")
    for p in outline.exterior.coords:
        print(f"  ({p[0]:.3f}, {p[1]:.3f})")
    for i,c in enumerate(cores):
        print("core", i, "bounds", [round(v,3) for v in c.bounds], "area", round(c.area,2))
    interior = outline.buffer(-0.3, join_style=2)
    print("interior area (facade 0.3):", interior.area)
    print("interior bounds", interior.bounds)
