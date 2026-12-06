import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/prompt.md')) if False else None

outline = [[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
core = [[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]

# main direction from edge (0,5.88)->(3.11,14.27)
d = np.array([3.11, 8.39]); d = d/np.linalg.norm(d)
v = d                      # "vertical" axis of building
u = np.array([d[1], -d[0]])  # "horizontal" axis
R = np.array([u, v])       # rows

def to_uv(p):
    return R @ np.array(p)

def to_xy(p):
    return R.T @ np.array(p)

if __name__ == '__main__':
    print('u axis', u, 'v axis', v)
    print('outline in uv:')
    for p in outline:
        q = to_uv(p)
        print(f'  ({q[0]:7.3f}, {q[1]:7.3f})   <- {p}')
    print('core in uv:')
    for p in core:
        q = to_uv(p)
        print(f'  ({q[0]:7.3f}, {q[1]:7.3f})')
    P = Polygon(outline)
    print('area', P.area)
