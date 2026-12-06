import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)

# rotation aligned with long edges
import numpy as np
top = np.array([38.77,13.65]) - np.array([3.64,22.75])
bot = np.array([35.29,0.02]) - np.array([3.64,8.33])
d = (top/np.linalg.norm(top) + bot/np.linalg.norm(bot))
d /= np.linalg.norm(d)
n = np.array([-d[1], d[0]])
o = np.array([3.64, 8.33])
def to_uv(p):
    q = np.array(p) - o
    return [float(q@d), float(q@n)]
def to_xy(p):
    q = o + p[0]*d + p[1]*n
    return [round(float(q[0]),2), round(float(q[1]),2)]

print('dir', d, 'angle', math.degrees(math.atan2(d[1],d[0])))
ouv = [to_uv(p) for p in data['outline']]
us = [p[0] for p in ouv]; vs = [p[1] for p in ouv]
print('u range', min(us), max(us), 'v range', min(vs), max(vs))
print('outline uv:')
for p in ouv: print([round(x,2) for x in p])
for c in data['cores']:
    print(c['type'], 'area', Polygon(c['polygon']).area)
    print([[round(x,2) for x in to_uv(p)] for p in c['polygon']])
