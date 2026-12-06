import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area, 'given', data['plate_area'])
print('bounds', outline.bounds)

# long edge direction from (13.57,20.89)->(15.28,21.67)
th = math.atan2(21.67-20.89, 15.28-13.57)
print('theta deg', math.degrees(th))
c, s = math.cos(th), math.sin(th)
def to_st(p):
    x, y = p
    return (x*c + y*s, -x*s + y*c)
def to_xy(p):
    a, b = p
    return (a*c - b*s, a*s + b*c)

ost = [to_st(p) for p in data['outline']]
print('s range', min(p[0] for p in ost), max(p[0] for p in ost))
print('t range', min(p[1] for p in ost), max(p[1] for p in ost))

for core in data['cores']:
    poly = Polygon(core['polygon'])
    cst = [to_st(p) for p in core['polygon']]
    ss = [p[0] for p in cst]; tt = [p[1] for p in cst]
    print(core['type'], 'area %.2f' % poly.area,
          's [%.2f, %.2f] t [%.2f, %.2f]' % (min(ss), max(ss), min(tt), max(tt)))

# sample width of plate at various s
from shapely.geometry import MultiPoint
for sv in np.arange(0, 46, 2.0):
    line = LineString([(sv, -30), (sv, 40)])
    inter = outline.intersection(Polygon([(sv,-30),(sv+0.001,-30),(sv+0.001,40),(sv,40)]))
    # transform outline to st once
    pass

ostpoly = Polygon(ost)
print('st polygon area', ostpoly.area)
for sv in np.arange(0, 46, 2.0):
    line = LineString([(sv, -30), (sv, 40)])
    inter = ostpoly.intersection(line)
    if inter.is_empty:
        print('s=%.1f empty' % sv); continue
    ys = [p[1] for seg in (inter.geoms if hasattr(inter,'geoms') else [inter]) for p in seg.coords]
    print('s=%5.1f  t [%6.2f, %6.2f] width %5.2f' % (sv, min(ys), max(ys), max(ys)-min(ys)))
