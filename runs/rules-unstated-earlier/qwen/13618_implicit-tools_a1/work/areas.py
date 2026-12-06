import json
import numpy as np
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
u = np.array([0.89936785, -0.43719271]); v = np.array([0.43719271, 0.89936785])
R = np.array([u, v])  # rows: to_st = R @ p
def to_st_poly(pts):
    return [tuple(R @ np.array(p)) for p in pts]
outline_st = Polygon(to_st_poly(data['outline']))
cores_st = [Polygon(to_st_poly(c['polygon'])) for c in data['cores']]
FAC = 0.3
facade_band = outline_st.difference(outline_st.buffer(-FAC))
usable = outline_st.difference(facade_band)
for c in cores_st:
    usable = usable.difference(c)
print('usable area (no internal walls)', usable.area)
print('outline bounds', outline_st.bounds)

# cumulative usable area as function of s (clip to s<=x)
def area_left(x):
    return usable.intersection(box(-20, 10, x, 40)).area
for x in [-9,-8,-7,-6,-5,-4,-3.55,-3,-2,-1.14,0,1,2,3,4,5,6,7,8,9,10,11,12,13.01,14,15.41,16,17,18,19,20,21,22,23,24,25,26,27,28,29.57,30,31,31.97,32,33,34,35,36,37,38,39,40]:
    print(f's<={x:6.2f}  area={area_left(x):7.2f}')
