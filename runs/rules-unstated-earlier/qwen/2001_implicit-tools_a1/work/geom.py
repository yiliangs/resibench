import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

DATA = json.load(open('/home/agent/work/prompt.md'.replace('prompt.md','input.json'))) if False else None

outline = [[0.0, 6.11], [2.0, 7.69], [2.69, 7.61], [3.04, 10.76], [3.11, 11.39], [2.84, 11.41], [2.67, 11.43], [2.67, 11.44], [2.66, 11.44], [2.82, 12.81], [2.39, 12.85], [2.12, 12.88], [1.16, 14.08], [0.54, 14.85], [1.56, 15.65], [2.53, 16.42], [2.8, 16.39], [3.21, 16.35], [3.36, 17.67], [3.82, 17.63], [4.14, 20.53], [4.23, 21.34], [4.24, 21.42], [3.53, 21.5], [3.04, 22.11], [1.96, 23.47], [2.82, 24.15], [3.95, 25.03], [4.81, 24.94], [4.85, 25.32], [4.94, 26.23], [4.79, 26.24], [4.82, 26.49], [5.55, 26.41], [5.78, 26.39], [5.8, 26.39], [5.85, 26.38], [8.98, 26.05], [10.37, 27.18], [11.03, 27.72], [11.04, 27.71], [11.05, 27.72], [12.66, 25.64], [16.79, 25.2], [16.83, 25.2], [16.8, 24.95], [16.33, 20.8], [16.03, 18.06], [17.67, 15.99], [17.47, 15.84], [15.59, 14.36], [14.97, 14.43], [14.95, 14.43], [14.9, 14.0], [14.88, 13.78], [14.76, 12.74], [14.74, 12.55], [14.73, 12.4], [14.71, 12.3], [14.69, 12.09], [15.33, 12.02], [15.34, 12.02], [16.99, 9.95], [16.99, 9.94], [16.3, 9.4], [14.92, 8.31], [14.3, 2.81], [14.12, 1.23], [14.12, 1.22], [10.12, 1.64], [10.1, 1.65], [9.99, 1.66], [9.86, 1.56], [7.89, 0.0], [6.22, 2.09], [3.16, 2.41], [2.1, 2.52], [2.13, 2.77], [2.3, 2.75], [2.35, 3.18], [2.42, 3.9], [2.43, 4.03], [2.3, 4.05], [1.96, 4.08], [1.59, 4.12]]
cores = [{"type": "shaft", "polygon": [[10.14, 18.79], [10.12, 18.62], [8.17, 18.82], [8.19, 19.04], [10.14, 18.83]]}, {"type": "shaft", "polygon": [[8.29, 10.58], [8.27, 10.43], [7.32, 10.53], [7.34, 10.68], [7.37, 10.68]]}, {"type": "staircase", "polygon": [[11.51, 15.82], [11.41, 14.9], [14.7, 14.55], [14.69, 14.46], [14.7, 14.46], [14.42, 12.05], [9.92, 12.55], [10.14, 14.5], [10.15, 14.5], [10.17, 14.76], [10.31, 15.95], [10.36, 15.94], [10.41, 15.94]]}, {"type": "shaft", "polygon": [[11.51, 21.85], [11.56, 22.28], [11.72, 22.27], [11.68, 21.84]]}, {"type": "elevator", "polygon": [[8.49, 14.67], [9.96, 14.52], [9.8, 13.14], [8.33, 13.29]]}, {"type": "shaft", "polygon": [[9.8, 5.55], [9.76, 5.15], [9.62, 5.17], [9.67, 5.57]]}]
programme = [{"unit_index": 0, "rooms": 2.5, "net_area": 53}, {"unit_index": 1, "rooms": 4.5, "net_area": 105}, {"unit_index": 2, "rooms": 3.5, "net_area": 85}]

# rotated frame: long axis direction (a,1); a = dx/dy of long walls
a = 0.111
n = math.sqrt(1+a*a)
def to_st(x,y):
    return ((x - a*y)/n, (a*x + y)/n)
def to_xy(s,t):
    return ((s + a*t)/n, (t - a*s)/n)

OUT = Polygon(outline)
print("plate area", OUT.area)
CORES = [Polygon(c["polygon"]) for c in cores]

def interior(facade):
    return OUT.buffer(-facade, join_style=2)

if __name__ == "__main__":
    for f in (0.2,0.3):
        I = interior(f)
        print("facade",f,"interior area", round(I.area,2))
    print("cores in st:")
    for c in cores:
        P = Polygon(c["polygon"])
        pts = [to_st(x,y) for x,y in c["polygon"]]
        ss=[p[0] for p in pts]; tt=[p[1] for p in pts]
        print(c["type"], "s",round(min(ss),2),round(max(ss),2),"t",round(min(tt),2),round(max(tt),2),"area",round(P.area,2))
    # interior bounds in st
    I = interior(0.2)
    pts=[to_st(x,y) for x,y in I.exterior.coords]
    print("interior s", round(min(p[0] for p in pts),2), round(max(p[0] for p in pts),2),
          "t", round(min(p[1] for p in pts),2), round(max(p[1] for p in pts),2))
