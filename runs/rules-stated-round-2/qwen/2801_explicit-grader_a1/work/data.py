import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

INPUT = {"floor_id": 2801, "units": 4, "outline": [[0.0, 5.64], [0.06, 6.0], [0.26, 5.97], [0.8, 9.36], [0.59, 9.39], [0.65, 9.75], [0.74, 9.74], [1.02, 9.7], [0.99, 9.51], [2.11, 9.32], [2.13, 9.43], [2.83, 13.81], [3.32, 16.83], [2.21, 17.01], [2.17, 16.82], [1.81, 16.87], [1.87, 17.23], [2.07, 17.2], [2.32, 18.81], [2.61, 20.59], [2.4, 20.63], [2.46, 20.99], [2.83, 20.93], [2.8, 20.74], [3.92, 20.56], [3.95, 20.74], [3.96, 20.74], [4.21, 22.3], [4.58, 24.59], [4.99, 27.17], [4.4, 27.26], [3.87, 27.35], [3.84, 27.15], [3.54, 27.19], [3.48, 27.21], [3.5, 27.36], [3.53, 27.57], [3.73, 27.54], [4.03, 29.42], [4.27, 30.92], [4.24, 30.93], [4.07, 30.96], [4.13, 31.32], [4.36, 31.28], [4.49, 31.26], [4.46, 31.08], [4.76, 31.03], [5.59, 30.9], [6.31, 35.38], [6.79, 38.4], [6.04, 38.52], [5.67, 38.58], [5.64, 38.4], [5.57, 38.41], [5.28, 38.46], [5.33, 38.82], [5.53, 38.79], [5.83, 40.64], [6.08, 42.17], [5.87, 42.21], [5.93, 42.57], [6.29, 42.51], [6.26, 42.31], [7.4, 42.13], [7.96, 45.63], [8.15, 45.6], [12.14, 44.96], [12.16, 44.96], [13.89, 44.68], [20.83, 43.56], [20.83, 43.53], [20.93, 43.52], [20.62, 41.6], [19.82, 36.61], [20.09, 36.56], [20.45, 36.51], [20.48, 36.7], [20.73, 36.66], [20.83, 36.64], [20.77, 36.28], [20.58, 36.31], [20.19, 33.92], [20.3, 33.9], [21.08, 33.77], [21.06, 33.61], [20.37, 33.72], [20.11, 32.16], [19.96, 31.16], [19.92, 30.91], [19.71, 30.94], [19.33, 28.55], [19.52, 28.52], [19.47, 28.16], [19.11, 28.22], [19.14, 28.41], [18.82, 28.46], [18.51, 28.51], [17.45, 21.95], [17.45, 21.9], [17.41, 21.7], [17.31, 21.05], [17.31, 21.04], [16.8, 17.9], [17.5, 17.79], [17.27, 16.39], [17.23, 16.39], [16.58, 16.5], [16.34, 15.04], [16.98, 14.93], [17.01, 15.13], [17.36, 15.07], [17.3, 14.71], [17.1, 14.74], [16.93, 13.71], [16.71, 12.35], [16.78, 12.34], [16.83, 12.33], [17.6, 12.2], [17.58, 12.04], [17.49, 12.06], [16.89, 12.15], [16.48, 9.59], [16.49, 9.59], [16.45, 9.34], [16.23, 9.37], [16.04, 8.17], [15.85, 6.98], [16.05, 6.94], [15.99, 6.59], [15.64, 6.64], [15.67, 6.85], [15.35, 6.9], [15.04, 6.95], [14.96, 6.46], [14.8, 5.47], [15.51, 5.36], [15.28, 3.96], [15.04, 4.0], [14.58, 4.08], [13.97, 0.33], [13.92, 0.0], [8.69, 0.84], [5.24, 1.4], [5.17, 1.41], [5.15, 1.41], [4.41, 1.53], [0.96, 2.08], [1.01, 2.41], [1.52, 5.59], [0.66, 5.73], [0.39, 5.77], [0.36, 5.58], [0.07, 5.63]], "plate_area": 616.96, "condition": "given", "cores": [{"type": "shaft", "polygon": [[7.24, 12.25], [7.27, 12.43], [9.53, 12.07], [9.51, 11.89]]}, {"type": "shaft", "polygon": [[10.75, 34.0], [13.01, 33.64], [12.98, 33.46], [10.72, 33.83]]}, {"type": "shaft", "polygon": [[6.09, 1.62], [6.12, 1.78], [7.88, 1.5], [7.86, 1.33]]}, {"type": "staircase", "polygon": [[17.84, 31.51], [14.64, 32.02], [15.03, 34.48], [18.25, 33.97], [20.09, 33.68], [19.69, 31.2], [17.84, 31.5]]}, {"type": "shaft", "polygon": [[11.35, 23.07], [11.33, 22.91], [9.57, 23.19], [9.59, 23.35]]}, {"type": "shaft", "polygon": [[9.52, 22.89], [11.25, 22.61], [11.22, 22.47], [9.5, 22.75]]}, {"type": "staircase", "polygon": [[14.37, 9.93], [11.16, 10.45], [11.56, 12.92], [16.62, 12.1], [16.22, 9.63]]}, {"type": "shaft", "polygon": [[12.99, 44.46], [14.72, 44.18], [14.7, 44.01], [12.96, 44.29]]}], "programme": [{"unit_index": 0, "rooms": 4.5, "net_area": 113}, {"unit_index": 1, "rooms": 4.5, "net_area": 113}, {"unit_index": 2, "rooms": 4.5, "net_area": 113}, {"unit_index": 3, "rooms": 4.5, "net_area": 113}]}

outline = Polygon(INPUT["outline"])
cores = []
for c in INPUT["cores"]:
    p = c["polygon"]
    if isinstance(p, dict):
        poly = Polygon(p["exterior"], p.get("holes", []))
    else:
        poly = Polygon(p)
    cores.append((c["type"], poly))

# main direction: longest edge direction weighted
def edge_dirs(poly):
    cs = list(poly.exterior.coords)
    out = []
    for a, b in zip(cs[:-1], cs[1:]):
        d = np.array(b) - np.array(a)
        L = np.linalg.norm(d)
        if L > 1e-9:
            out.append((L, d / L))
    return out

# choose angle from long edges (>3m), weighted by length^2, modulo 90
edges = edge_dirs(outline)
ang_candidates = []
for L, d in edges:
    if L > 3:
        a = math.degrees(math.atan2(d[1], d[0])) % 90.0
        ang_candidates.append((L * L, a))
# cluster
ang_candidates.sort()
best = None
for w, a in ang_candidates:
    tot = 0.0; sx = 0.0; sy = 0.0
    for w2, a2 in ang_candidates:
        dd = (a2 - a + 45) % 90 - 45
        if abs(dd) < 3:
            tot += w2
            sx += w2 * math.cos(math.radians(2 * dd))
            sy += w2 * math.sin(math.radians(2 * dd))
    mean = a + math.degrees(math.atan2(sy, sx)) / 2
    if best is None or tot > best[0]:
        best = (tot, mean % 90)
ANG = best[1]
print("main angle deg:", ANG)

# local frame: u across (short, x'), v along (long, y'). Rotate by -ANG so long edges vertical.
TH = math.radians(ANG)
def to_local(pt):
    x, y = pt
    # rotate by -(90-ANG)? we want long direction (ANG from x axis ~80deg) to become y axis
    # rotate by -ANG: long dir -> x axis. then swap: u = y_rot (across), v = x_rot (along)
    xr = x * math.cos(TH) + y * math.sin(TH)
    yr = -x * math.sin(TH) + y * math.cos(TH)
    return (-yr, xr)  # (U across east+, V along)

def to_global(uv):
    u, v = uv
    xr, yr = v, -u
    x = xr * math.cos(TH) - yr * math.sin(TH)
    y = xr * math.sin(TH) + yr * math.cos(TH)
    return (x, y)

loc_outline = Polygon([to_local(p) for p in INPUT["outline"]])
print("local bounds:", loc_outline.bounds, "area", loc_outline.area)
for t, p in cores:
    lp = Polygon([to_local(q) for q in p.exterior.coords])
    print(t, "local bounds", tuple(round(v, 2) for v in lp.bounds), "area", round(lp.area, 2))
