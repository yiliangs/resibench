import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

OUTLINE = [[6.49, 5.35], [6.43, 5.65], [10.31, 6.45], [8.87, 13.43], [8.68, 14.31], [8.0, 14.17], [7.2, 18.01], [7.85, 18.15], [7.78, 18.49], [7.81, 18.5], [6.93, 22.76], [6.3, 25.8], [5.37, 25.61], [4.52, 29.71], [5.45, 29.9], [3.96, 37.09], [3.26, 36.95], [2.65, 39.87], [3.32, 40.01], [2.63, 43.33], [2.45, 44.22], [2.31, 44.89], [1.53, 48.67], [0.86, 48.53], [0.0, 52.65], [2.88, 53.25], [3.03, 52.53], [14.56, 54.92], [14.62, 54.62], [14.61, 54.62], [17.0, 43.11], [18.01, 38.23], [18.08, 37.86], [18.14, 37.62], [20.63, 25.6], [20.83, 24.63], [20.94, 24.12], [22.97, 14.32], [24.03, 9.22], [27.91, 10.02], [27.96, 9.78], [30.18, 10.24], [30.55, 8.49], [31.11, 5.8], [31.42, 5.86], [31.5, 5.51], [21.43, 3.42], [20.96, 3.32], [19.91, 3.11], [15.17, 2.12], [4.93, 0.0], [4.86, 0.35], [5.17, 0.42], [4.25, 4.88]]

CORES = [
 {"type":"staircase","polygon": [[16.87, 42.16], [17.83, 37.57], [16.78, 37.36], [16.41, 39.11], [16.32, 39.09], [16.3, 39.19], [14.19, 38.75], [14.22, 38.58], [14.24, 38.58], [14.59, 36.9], [13.01, 36.58], [12.06, 41.16]]},
 {"type":"elevator","polygon": [[14.7, 36.93], [14.35, 38.61], [16.22, 39.0], [16.57, 37.31]]},
 {"type":"elevator","polygon": [[15.6, 4.46], [17.34, 4.82], [17.71, 3.02], [15.97, 2.66]]},
 {"type":"staircase","polygon": {"exterior": [[20.47, 3.59], [17.88, 3.05], [15.87, 12.74], [18.46, 13.28]], "holes": [[[17.67, 11.8], [17.37, 11.74], [18.33, 7.13], [18.63, 7.19]]]}}
]

# rotated frame: s along building (up), t across (east)
p0 = (24.03, 9.22); p1 = (17.0, 43.11)
dx, dy = p1[0]-p0[0], p1[1]-p0[1]
n = math.hypot(dx, dy)
AX, AY = dx/n, dy/n          # s direction
BX, BY = -AY, AX             # t direction  (perp, pointing east-ish)
# wait: perp of (AX,AY) is (-AY,AX); check it points +x: AX<0 so -AY<0 -> wrong sign
BX, BY = AY, -AX

def st_to_xy(s, t):
    return (s*AX + t*BX, s*AY + t*BY)

def xy_to_st(x, y):
    return (x*AX + y*AY, x*BX + y*BY)

outline = Polygon(OUTLINE)

def core_poly(c):
    p = c["polygon"]
    if isinstance(p, dict):
        return Polygon(p["exterior"], p["holes"])
    return Polygon(p)

cores = [core_poly(c) for c in CORES]
core_union = unary_union(cores)

def rect_st(s0, s1, t0, t1):
    pts = [st_to_xy(s, t) for s, t in [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]]
    return Polygon(pts)

if __name__ == "__main__":
    fac = 0.3
    interior = outline.buffer(-fac, join_style=2)
    free = interior.difference(core_union)
    print("plate", outline.area, "interior", interior.area, "free", free.area)
    for c, cp in zip(CORES, cores):
        s0,t0 = xy_to_st(*cp.bounds[:2]); s1,t1 = xy_to_st(*cp.bounds[2:])
        print(c["type"], "area", round(cp.area,2), "bounds st approx", [round(v,2) for v in (s0,t0,s1,t1)])
    zones = {
      "bottom_west (s-0.7..4.22,t<16.6)": rect_st(-0.7,4.22,4.0,16.6),
      "bottom_east (s-0.7..4.14,t>20.77)": rect_st(-0.7,4.14,20.77,32.0),
      "east_strip (s4.14..9.25,t20.77..25.4)": rect_st(4.14,9.25,20.77,25.4),
      "west_bar (s4.22..33.17,t11.4..16.6)": rect_st(4.22,33.17,10.0,16.6),
      "east_bar (s9.25..31.67,t18.4..25.4)": rect_st(9.25,31.67,18.4,25.4),
      "east_topstrip (s31.67..33.17,t20.17..25.4)": rect_st(31.67,33.17,20.17,25.4),
      "west_top (s33.17..50.82,t<18.37)": rect_st(33.17,50.82,10.0,18.37),
      "east_top (s37.86..50.82,t>20.17)": rect_st(37.86,50.82,20.17,25.4),
      "mid_top (s39.36..50.82,t18.37..20.17)": rect_st(39.36,50.82,18.37,20.17),
    }
    for name, r in zones.items():
        print(name, round(free.intersection(r).area,2))
