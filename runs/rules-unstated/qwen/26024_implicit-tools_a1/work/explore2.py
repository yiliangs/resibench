import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

outline = [[9.49, 0.24], [9.38, 0.06], [9.34, 0.0], [9.26, 0.05], [9.26, 0.06], [8.26, 0.79], [0.0, 6.84], [0.11, 6.99], [0.09, 7.01], [1.46, 9.29], [2.59, 11.16], [4.79, 14.8], [5.1, 14.61], [5.45, 14.4], [6.79, 16.62], [6.83, 16.69], [5.46, 17.52], [1.21, 20.08], [1.32, 20.26], [5.85, 27.76], [6.12, 27.6], [6.73, 28.62], [6.83, 28.55], [6.92, 28.5], [6.87, 28.42], [6.78, 28.27], [9.77, 26.47], [9.91, 26.7], [9.98, 26.66], [10.11, 26.58], [9.51, 25.59], [9.44, 25.47], [14.63, 22.34], [14.82, 22.22], [16.05, 21.48], [17.88, 20.38], [21.25, 18.34], [21.92, 19.44], [22.12, 19.33], [21.98, 19.09], [24.96, 17.29], [25.1, 17.53], [25.3, 17.41], [24.68, 16.39], [24.95, 16.23], [23.42, 13.7], [20.44, 8.77], [20.31, 8.55], [16.28, 10.99], [15.63, 11.37], [15.15, 11.67], [14.46, 10.53], [14.51, 10.5], [13.65, 9.07], [10.6, 4.03], [11.52, 3.48], [11.6, 3.43], [11.48, 3.23], [11.29, 3.34], [11.09, 3.01], [9.44, 0.27]]
stair_ext = [[8.91, 11.78], [9.69, 13.08], [9.88, 13.39], [10.37, 14.2], [10.6, 14.58], [10.58, 14.59], [9.52, 15.45], [11.45, 18.65], [14.26, 16.95], [12.34, 13.76], [11.81, 13.92], [11.76, 13.95], [11.68, 13.8], [9.78, 10.66], [8.64, 11.35], [8.74, 11.5]]
stair_hole = [[10.98, 15.63], [11.87, 15.1], [11.89, 15.09], [12.54, 16.18], [12.55, 16.18], [12.58, 16.23], [12.53, 16.26], [12.52, 16.25], [11.56, 16.72], [11.54, 16.67], [10.93, 15.66], [10.98, 15.64]]
shaft = [[11.76, 13.79], [11.79, 13.85], [12.29, 13.7], [12.19, 13.54], [11.8, 13.77]]

ANG = -31.1
def rot(p):
    x,y = p
    c,s = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
    return (x*c + y*s, -x*s + y*c)

Po = Polygon([rot(p) for p in outline])
Ps = Polygon([rot(p) for p in stair_ext], [[rot(p) for p in stair_hole]])
Pf = Polygon([rot(p) for p in shaft])
print('rot outline bounds', Po.bounds)
print('stair bounds', Ps.bounds, 'area', Ps.area)
print('shaft bounds', Pf.bounds, 'area', Pf.area)
print('rot outline coords:')
for p in Po.exterior.coords:
    print(round(p[0],2), round(p[1],2))
print('stair ext rot:')
for p in Ps.exterior.coords:
    print(round(p[0],2), round(p[1],2))
print('stair hole rot:')
for p in Ps.interiors[0].coords:
    print(round(p[0],2), round(p[1],2))

# ascii map
minx,miny,maxx,maxy = Po.bounds
W = 100
H = 60
sx = (maxx-minx)/W
sy = (maxy-miny)/H
from shapely.prepared import prep
pPo, pPs, pPf = prep(Po), prep(Ps), prep(Pf)
for j in range(H-1,-1,-1):
    row=''
    y = miny + (j+0.5)*sy
    for i in range(W):
        x = minx + (i+0.5)*sx
        pt = Point(x,y)
        if pPf.contains(pt): row+='#'
        elif pPs.contains(pt): row+='S'
        elif pPo.contains(pt): row+='.'
        else: row+=' '
    print(row)
