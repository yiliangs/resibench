import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point

THETA = 43.956574603743576
OUTLINE = [[0.0, 8.54], [0.22, 8.76], [6.41, 14.69], [6.59, 14.87], [6.85, 15.12], [7.24, 14.71], [7.25, 14.72], [7.63, 15.08], [9.64, 17.01], [15.17, 22.32], [15.14, 22.35], [15.38, 22.58], [16.13, 21.81], [16.8, 22.45], [18.71, 20.48], [18.04, 19.82], [18.25, 19.6], [23.71, 13.93], [23.68, 13.89], [20.7, 11.0], [20.56, 10.86], [20.37, 10.68], [21.02, 10.02], [18.34, 7.42], [17.68, 8.1], [17.57, 8.0], [17.55, 8.02], [15.88, 6.39], [15.21, 5.74], [15.19, 5.72], [15.82, 5.07], [13.16, 2.49], [12.0, 3.69], [8.16, 0.0], [7.94, 0.22], [7.96, 0.24], [4.76, 3.57], [2.58, 5.85], [1.96, 5.24], [0.16, 7.12], [0.78, 7.72]]
STAIR = [[13.02, 12.23], [11.12, 10.38], [11.01, 10.49], [11.02, 10.49], [7.32, 14.36], [9.21, 16.17]]
SHAFTS = [[[14.74, 10.8], [14.86, 10.67], [14.71, 10.53], [14.59, 10.66]],
          [[6.55, 10.81], [6.72, 10.98], [6.86, 10.83], [6.69, 10.67]],
          [[13.24, 15.7], [13.1, 15.85], [13.37, 16.12], [13.52, 15.97]],
          [[14.47, 11.08], [14.63, 10.91], [14.48, 10.77], [14.32, 10.94]]]
CORES = [STAIR] + SHAFTS
PROGRAM = [{"unit_index":0,"rooms":3.5,"net_area":94},{"unit_index":1,"rooms":4.5,"net_area":102}]
PLATE = 262.92

def to_world(pts):
    c, s = math.cos(math.radians(THETA)), math.sin(math.radians(THETA))
    return [[round(x*c - y*s, 2), round(x*s + y*c, 2)] for x, y in pts]
def W(path, t): return {"path": to_world(path), "thickness": t}
def L(at, typ, unit=None):
    d = {"at": to_world([at])[0], "type": typ}
    if unit is not None: d["unit"] = unit
    return d
def D(at, width, kind): return {"at": to_world([at])[0], "width": width, "kind": kind}

FACADE = 0.3
walls, labels, doors = [], [], []

# ---- shared stair / party walls ----
walls.append(W([[15.10, 5.60], [15.10, -6.50]], 0.20))   # party wall + stair left edge (offset out of core)
walls.append(W([[17.86, 5.30], [17.86, -0.24]], 0.15))   # stair right edge
walls.append(W([[15.10, -0.32], [17.86, -0.32]], 0.15))  # stair bottom edge (offset out of core)
# shaft enclosure walls
walls.append(W([[17.86, -2.07], [18.15, -2.07], [18.15, -2.67], [17.86, -2.67]], 0.10))
walls.append(W([[20.39, 2.07], [20.86, 2.07], [20.86, 2.36], [20.39, 2.36], [20.39, 2.07]], 0.10))
walls.append(W([[12.18, 3.00], [12.50, 3.00], [12.50, 3.28], [12.18, 3.28], [12.18, 3.00]], 0.10))

# ================= UNIT 0 =================
walls.append(W([[6.0, 0.4], [11.4, 0.4]], 0.12))         # living | bedB
walls.append(W([[11.4, 3.0], [15.22, 3.0]], 0.12))       # kitchen | hall
walls.append(W([[11.4, 3.0], [11.4, 5.9]], 0.0))         # living | kitchen (open)
walls.append(W([[11.4, 0.4], [11.4, 3.0]], 0.12))        # living | hall
walls.append(W([[11.4, -1.0], [11.4, 0.4]], 0.12))       # bedB | hall
walls.append(W([[11.4, -6.3], [11.4, -2.6]], 0.12))      # stem | bath
walls.append(W([[10.0, -5.5], [10.0, 0.4]], 0.12))       # bedA/bedB | stem
walls.append(W([[6.0, -2.6], [10.0, -2.6]], 0.12))       # bedB | bedA
walls.append(W([[11.4, -2.6], [15.22, -2.6]], 0.12))     # hall | bath/storage
walls.append(W([[13.4, -6.3], [13.4, -2.6]], 0.12))      # bath | storage
walls.append(W([[11.2, -6.14], [14.91, -6.14]], 0.12))   # balcony head
labels += [
    L([8.6, 3.2], "living", 0),
    L([13.3, 4.5], "kitchen", 0),
    L([13.3, 1.6], "corridor", 0),
    L([8.0, -1.1], "bedroom", 0),
    L([8.0, -4.0], "bedroom", 0),
    L([12.3, -4.0], "bathroom", 0),
    L([14.3, -4.0], "storeroom", 0),
    L([13.0, -6.6], "balcony", 0),
]
doors += [
    D([15.10, 1.7], 1.0, "entrance"),
    D([11.4, 1.7], 0.9, "room"),
    D([10.0, -1.5], 0.9, "room"),
    D([10.0, -4.0], 0.9, "room"),
    D([12.3, -2.6], 0.9, "room"),
    D([14.3, -2.6], 0.9, "room"),
    D([12.3, -6.14], 0.9, "room"),
]

# ================= UNIT 1 =================
walls.append(W([[15.22, -2.0], [26.5, -2.0]], 0.12))     # hall | bedrooms
walls.append(W([[17.86, 1.0], [26.5, 1.0]], 0.12))       # hall | living/kitchen
walls.append(W([[23.6, 1.0], [23.6, 5.3]], 0.0))         # living | kitchen (open)
walls.append(W([[17.86, -6.3], [17.86, -2.0]], 0.12))    # bedA | bath1
walls.append(W([[19.4, -7.2], [19.4, -2.0]], 0.12))      # bath1 | bedB
walls.append(W([[22.09, -7.2], [22.09, -2.0]], 0.12))    # bedB | WC/storage
walls.append(W([[22.09, -3.6], [23.6, -3.6]], 0.12))     # WC | storage
walls.append(W([[23.6, -6.3], [23.6, -2.0]], 0.12))      # storage | bedC
walls.append(W([[26.44, 1.75], [26.44, 4.5]], 0.12))     # kitchen | right-bay balcony
labels += [
    L([20.5, 3.4], "living", 1),
    L([25.0, 3.4], "kitchen", 1),
    L([21.0, 0.2], "corridor", 1),
    L([16.5, -4.0], "bedroom", 1),
    L([20.7, -4.0], "bedroom", 1),
    L([25.0, -4.0], "bedroom", 1),
    L([18.6, -4.0], "bathroom", 1),
    L([22.8, -2.8], "bathroom", 1),
    L([22.8, -4.6], "storeroom", 1),
    L([26.9, 3.1], "balcony", 1),
]
doors += [
    D([16.5, -0.32], 1.0, "entrance"),
    D([20.5, 1.0], 0.9, "room"),
    D([16.5, -2.0], 0.9, "room"),
    D([18.6, -2.0], 0.9, "room"),
    D([20.7, -2.0], 0.9, "room"),
    D([22.8, -2.0], 0.9, "room"),
    D([25.0, -2.0], 0.9, "room"),
    D([22.8, -3.6], 0.9, "room"),
    D([26.44, 3.1], 0.9, "room"),
]

def extend(walls, ext=0.10):
    out = []
    for w in walls:
        p = [list(q) for q in w["path"]]
        if p[0] != p[-1] and len(p) >= 2:
            d0 = np.array(p[0]) - np.array(p[1]); d0 = d0/np.linalg.norm(d0)
            d1 = np.array(p[-1]) - np.array(p[-2]); d1 = d1/np.linalg.norm(d1)
            p[0] = (np.array(p[0]) + d0*ext).tolist()
            p[-1] = (np.array(p[-1]) + d1*ext).tolist()
            p = [[round(x, 2), round(y, 2)] for x, y in p]
        out.append({"path": p, "thickness": w["thickness"]})
    return out
walls = extend(walls)

layout = {"facade": FACADE, "walls": walls, "labels": labels, "doors": doors}
json.dump(layout, open('/home/agent/work/layout.json', 'w'))
print("wrote layout.json:", len(walls), "walls,", len(labels), "labels,", len(doors), "doors")
