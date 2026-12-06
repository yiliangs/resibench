import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
top = np.array([38.77,13.65]) - np.array([3.64,22.75])
bot = np.array([35.29,0.02]) - np.array([3.64,8.33])
d = (top/np.linalg.norm(top) + bot/np.linalg.norm(bot)); d /= np.linalg.norm(d)
n = np.array([-d[1], d[0]]); o = np.array([3.64, 8.33])
def to_uv(p):
    q = np.array(p) - o; return (float(q@d), float(q@n))
def to_xy(p):
    q = o + p[0]*d + p[1]*n; return (float(q[0]), float(q[1]))

# work in uv: transform outline and cores
ouv = Polygon([to_uv(p) for p in data['outline']])
facade = 0.3
inner = ouv.buffer(-facade, join_style=2)
cores_uv = [Polygon([to_uv(p) for p in c['polygon']]) for c in data['cores']]
print('inner area', inner.area)
print('inner bounds', inner.bounds)
for i,c in enumerate(cores_uv): print('core',i,c.bounds, c.area)

# corridor band v 4.5..5.88 centerlines, walls t=0.12 -> clear 4.56..5.82
# zone envelopes (before demising walls), u splits:
# stair1: u 3.66..10.76 (body 3.66..9.3 v7.31..9.43, landing 9.3..10.76 v5.94..9.43)
# stair2: u 18.31..25.39 (landing 18.31..19.91 v5.95..9.44, body 19.91..25.39 v7.33..9.44)
st1, st2, shaft = cores_uv
def zone(u0,u1,v0,v1):
    return box(u0,v0,u1,v1).intersection(inner).difference(unary_union(cores_uv))

# west column u<3.66, east u>25.39, gap1 10.76..18.31
print('west col full', zone(-4,3.66,-1,15).area)
print('east col full', zone(25.39,34,-1,15).area)
print('gap1 full', zone(10.76,18.31,-1,15).area)
print('below st1', zone(3.66,10.76,-1,4.5).area)
print('above st1', zone(3.66,10.76,9.53,15).area)
print('below st2', zone(18.31,25.39,-1,4.5).area)
print('above st2', zone(18.31,25.39,9.54,15).area)
print('strip1', zone(3.66,9.3,5.88,7.22).area)
print('strip2', zone(19.91,25.39,5.88,7.23).area)
print('gap1 lower (v<4.5)', zone(10.76,18.31,-1,4.5).area)
print('gap1 upper (v>5.88)', zone(10.76,18.31,5.88,15).area)
print('corridor', box(3.66,4.5,25.39,5.88).intersection(inner).difference(unary_union(cores_uv)).area)
