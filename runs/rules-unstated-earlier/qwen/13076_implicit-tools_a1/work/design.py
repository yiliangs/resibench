import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
import numpy as np

data = json.load(open('/home/agent/work/prompt.md'.replace('prompt.md','input.json'))) if False else None

OUTLINE = [[3.32,13.36],[4.74,12.79],[4.82,12.99],[5.2,12.83],[6.51,12.3],[7.18,12.03],[7.8,11.79],[8.8,14.24],[9.14,15.07],[12.14,22.43],[12.54,23.43],[12.54,23.44],[12.86,23.31],[12.86,23.3],[15.62,22.2],[16.88,21.69],[16.75,21.36],[16.32,20.31],[17.24,19.94],[19.29,19.12],[19.66,20.04],[19.83,20.48],[20.16,20.35],[23.8,18.88],[23.78,18.82],[23.43,17.96],[23.44,17.95],[21.25,12.42],[18.65,5.84],[18.34,5.08],[18.19,5.14],[16.25,5.92],[16.02,6.01],[15.91,5.76],[15.79,5.46],[15.72,5.27],[15.67,5.14],[16.42,4.84],[17.06,4.58],[17.02,4.49],[15.37,0.37],[15.42,0.35],[15.38,0.26],[15.28,0.0],[10.63,1.87],[2.11,5.29],[2.11,5.3],[1.78,5.43],[1.95,5.84],[1.96,5.87],[0.12,6.6],[0.0,6.65],[2.7,13.61]]
CORES = [
 {"type":"elevator","polygon":[[16.31,11.19],[17.12,10.87],[16.56,9.48],[15.46,9.92],[16.02,11.33],[16.32,11.21]]},
 {"type":"shaft","polygon":[[17.04,9.29],[16.73,9.41],[17.29,10.8],[17.6,10.67]]},
 {"type":"staircase","polygon":[[15.85,11.39],[15.14,9.62],[13.52,10.27],[13.37,10.33],[13.03,9.51],[8.79,11.21],[8.85,11.37],[8.02,11.7],[9.02,14.15],[13.88,12.19]]},
]

# rotated frame: u along short axis (bottom edge), v along long axis
dx, dy = 15.28-2.11, 0.0-5.29
L = math.hypot(dx,dy)
ux, uy = dx/L, dy/L          # u ~ (0.928,-0.373)
vx, vy = -uy, ux             # v ~ (0.373,0.928)

def to_xy(s,t):
    return (s*ux + t*vx, s*uy + t*vy)
def to_st(x,y):
    return (x*ux + y*uy, x*vx + y*vy)

outline = Polygon(OUTLINE)
print("plate area", outline.area)
core_polys = [Polygon(c["polygon"]) for c in CORES]
for c,p in zip(CORES,core_polys):
    print(c["type"], "area", round(p.area,2), "frame bbox", [round(v,2) for v in p.bounds])

# print frame coords of outline for reference
print("outline frame:")
for x,y in OUTLINE:
    s,t = to_st(x,y)
    print(f"  ({x},{y}) -> s={s:.3f} t={t:.3f}")
