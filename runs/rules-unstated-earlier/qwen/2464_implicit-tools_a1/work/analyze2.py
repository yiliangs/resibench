import json, math
from shapely.geometry import Polygon
from shapely.affinity import rotate
from analyze import inp, out

TH = 24.5
r = lambda g: rotate(g, -TH, origin=(0,0))
ro = r(out)
print('rot bounds', [round(v,3) for v in ro.bounds])
x0,y0,x1,y1 = ro.bounds
print('L,W', round(x1-x0,3), round(y1-y0,3))
# simplify: check deviation of rotated outline from its bbox rect
rect = Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
print('rect area', rect.area, 'diff', rect.area-ro.area)
d = rect.difference(ro)
print('missing pieces:', d.area)
for c in inp['cores']:
    p = r(Polygon(c['polygon']))
    print(c['type'], 'area', round(p.area,2), 'bounds', [round(v,2) for v in p.bounds])
# print rotated outline vertices
print('rot outline:')
print([[round(x,2),round(y,2)] for x,y in ro.exterior.coords])
for c in inp['cores']:
    p = r(Polygon(c['polygon']))
    print(c['type'], [[round(x,2),round(y,2)] for x,y in p.exterior.coords])
