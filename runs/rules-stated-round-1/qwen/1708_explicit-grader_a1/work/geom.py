import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

INPUT = {"floor_id": 1708, "units": 3, "outline": [[1.59, 9.59], [1.49, 10.4], [1.51, 10.41], [0.52, 18.38], [0.49, 18.37], [0.39, 19.17], [0.36, 19.41], [0.4, 19.41], [0.4, 19.42], [0.02, 22.47], [0.53, 22.54], [0.03, 26.55], [0.0, 26.83], [0.17, 26.85], [0.31, 26.87], [0.32, 26.83], [8.37, 27.78], [9.51, 27.92], [9.52, 27.92], [9.56, 27.93], [10.26, 28.02], [10.26, 28.01], [11.21, 28.13], [11.79, 28.2], [12.05, 28.23], [12.23, 28.25], [12.74, 24.1], [13.96, 14.11], [13.97, 14.04], [14.02, 13.68], [14.51, 13.74], [14.54, 13.49], [14.08, 13.43], [14.35, 11.22], [14.51, 11.24], [14.78, 11.27], [14.81, 11.02], [14.32, 10.96], [15.46, 1.73], [15.49, 1.44], [10.12, 0.8], [3.9, 0.07], [3.65, 0.04], [3.31, 0.0], [2.78, 4.31], [2.27, 4.25], [2.01, 6.38], [1.61, 9.59]], "plate_area": 341.7, "condition": "given", "cores": [{"type": "shaft", "polygon": [[8.3, 10.28], [8.31, 10.18], [7.74, 10.11], [7.72, 10.21]]}, {"type": "staircase", "polygon": {"exterior": [[9.38, 10.6], [8.65, 16.23], [9.9, 16.38], [10.29, 13.22], [10.28, 13.22], [10.3, 13.05], [13.7, 13.47], [13.7, 13.46], [13.82, 13.48], [14.1, 11.19], [14.09, 11.19], [14.1, 11.1], [14.04, 11.09], [14.03, 11.12], [9.39, 10.55], [9.39, 10.6]], "holes": [[[10.67, 11.84], [12.8, 12.09], [12.79, 12.21], [10.66, 11.96]]]}}, {"type": "shaft", "polygon": [[6.14, 23.15], [6.13, 23.26], [6.69, 23.32], [6.7, 23.22]]}, {"type": "shaft", "polygon": [[8.31, 10.57], [8.32, 10.47], [7.66, 10.39], [7.65, 10.48]]}], "programme": [{"unit_index": 0, "rooms": 4.5, "net_area": 98}, {"unit_index": 1, "rooms": 4.5, "net_area": 103}, {"unit_index": 2, "rooms": 2.5, "net_area": 54}]}


def core_poly(c):
    p = c["polygon"]
    if isinstance(p, dict):
        return Polygon(p["exterior"], p.get("holes", []))
    return Polygon(p)


OUTLINE = Polygon(INPUT["outline"])
CORES = [core_poly(c) for c in INPUT["cores"]]

# main direction: length weighted mean of edge angles mod 90
def main_direction(poly):
    cs = list(poly.exterior.coords)
    num = 0.0
    den = 0.0
    for a, b in zip(cs[:-1], cs[1:]):
        d = np.array(b) - np.array(a)
        L = np.hypot(*d)
        if L < 0.5:
            continue
        ang = math.degrees(math.atan2(d[1], d[0])) % 90.0
        num += L * math.cos(math.radians(4 * ang))
        den += L * math.sin(math.radians(4 * ang))
    return (math.degrees(math.atan2(den, num)) / 4.0) % 90.0

THETA = main_direction(OUTLINE)
EV = np.array([math.cos(math.radians(THETA)), math.sin(math.radians(THETA))])
EU = np.array([-EV[1], EV[0]])
P0 = np.array([3.31, 0.0])


def to_frame(p):
    d = np.array(p, dtype=float) - P0
    return (float(d @ EU), float(d @ EV))


def to_world(a, b):
    p = P0 + a * EU + b * EV
    return [round(float(p[0]), 2), round(float(p[1]), 2)]


if __name__ == "__main__":
    print("theta", round(THETA, 3))
    print("outline frame bbox")
    fs = [to_frame(p) for p in INPUT["outline"]]
    print("a", round(min(f[0] for f in fs), 2), round(max(f[0] for f in fs), 2))
    print("b", round(min(f[1] for f in fs), 2), round(max(f[1] for f in fs), 2))
    for i, c in enumerate(INPUT["cores"]):
        p = c["polygon"]
        ext = p["exterior"] if isinstance(p, dict) else p
        print(i, c["type"], "area", round(CORES[i].area, 3))
        print("   ", [(round(to_frame(q)[0], 2), round(to_frame(q)[1], 2)) for q in ext])
    print("interior area facade .3:", round(OUTLINE.buffer(-0.3).area, 2))
    print("plate", OUTLINE.area)
