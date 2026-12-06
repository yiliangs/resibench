import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize

data = json.load(open('/home/agent/work/prompt.md')) if False else None
outline = [[9.49, 0.24], [9.38, 0.06], [9.34, 0.0], [9.26, 0.05], [9.26, 0.06], [8.26, 0.79], [0.0, 6.84], [0.11, 6.99], [0.09, 7.01], [1.46, 9.29], [2.59, 11.16], [4.79, 14.8], [5.1, 14.61], [5.45, 14.4], [6.79, 16.62], [6.83, 16.69], [5.46, 17.52], [1.21, 20.08], [1.32, 20.26], [5.85, 27.76], [6.12, 27.6], [6.73, 28.62], [6.83, 28.55], [6.92, 28.5], [6.87, 28.42], [6.78, 28.27], [9.77, 26.47], [9.91, 26.7], [9.98, 26.66], [10.11, 26.58], [9.51, 25.59], [9.44, 25.47], [14.63, 22.34], [14.82, 22.22], [16.05, 21.48], [17.88, 20.38], [21.25, 18.34], [21.92, 19.44], [22.12, 19.33], [21.98, 19.09], [24.96, 17.29], [25.1, 17.53], [25.3, 17.41], [24.68, 16.39], [24.95, 16.23], [23.42, 13.7], [20.44, 8.77], [20.31, 8.55], [16.28, 10.99], [15.63, 11.37], [15.15, 11.67], [14.46, 10.53], [14.51, 10.5], [13.65, 9.07], [10.6, 4.03], [11.52, 3.48], [11.6, 3.43], [11.48, 3.23], [11.29, 3.34], [11.09, 3.01], [9.44, 0.27]]
P = Polygon(outline)
print('area', P.area, 'valid', P.is_valid, 'bounds', P.bounds)
print('perimeter', P.length)
mrr = P.minimum_rotated_rectangle
print('mrr', list(mrr.exterior.coords), mrr.area)
# edge angles
coords = outline
for i in range(len(coords)):
    a = np.array(coords[i]); b = np.array(coords[(i+1)%len(coords)])
    d = b-a
    L = np.linalg.norm(d)
    if L > 1.0:
        print(i, coords[i], coords[(i+1)%len(coords)], round(L,2), round(math.degrees(math.atan2(d[1],d[0])),1))
