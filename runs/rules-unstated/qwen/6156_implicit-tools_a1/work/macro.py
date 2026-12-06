import json, math
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

d = json.load(open('/home/agent/work/input.json'))
th = math.radians(6.9)
c, s = math.cos(th), math.sin(th)
def rot(p):
    x, y = p
    return (x * c + y * s, -x * s + y * c)
R = Polygon([rot(p) for p in d['outline']])
cores = unary_union([Polygon([rot(q) for q in k['polygon']]) for k in d['cores']])
F = 0.3
inner = R.buffer(-F)

def left_edge(v):
    # left outline u at given v (rot frame), from steps
    steps = [(-2, 10.3), (1.55, 10.91), (10.33, 9.14), (15.56, 8.95), (19.81, 8.06), (23.33, 6.28), (28.52, 6.15), (29.63, 4.95), (34.86, 4.77)]
    u = steps[0][1]
    for vv, uu in steps:
        if v >= vv:
            u = uu
    return u

def right_edge(v):
    steps = [(-2, 17.15), (0.51, 23.5), (10.33, 23.55), (12.86, 21.55), (20.14, 20.65), (32.19, 17.39)]
    u = steps[0][1]
    for vv, uu in steps:
        if v >= vv:
            u = uu
    return u

def gross(v0, v1, uleft_fn, uright_fn):
    # integrate width
    n = 200
    a = 0.0
    for i in range(n):
        v = v0 + (v1 - v0) * (i + 0.5) / n
        a += max(0.0, uright_fn(v) - uleft_fn(v)) * (v1 - v0) / n
    return a

w = 1.6  # corridor clear width
def corr_right(v):
    return left_edge(v) + F + w

# macro: unit0 bottom..10.4 ; unit1 12.86..V1 ; unit3 V1..29.63 ; unit2 32.19..top
for V1 in [20.14, 20.6, 21.0]:
    g0 = gross(-1.32, 10.4, corr_right, right_edge)
    g1 = gross(12.86, V1, corr_right, right_edge)
    g3 = gross(V1, 29.63, corr_right, right_edge)
    g2 = gross(32.19, 39.45, corr_right, right_edge)
    print('V1', V1, 'gross', [round(x, 1) for x in (g0, g1, g3, g2)])
print('corridor gross full', round(gross(-1.32, 39.45, lambda v: left_edge(v) + F, corr_right), 1))
print('landing B pocket', round((15.01 - (9.14 + F)) * (12.86 - 10.33), 1))
print('landing A pocket', round((10.81 - (4.95 + F)) * (32.19 - 29.63), 1))
