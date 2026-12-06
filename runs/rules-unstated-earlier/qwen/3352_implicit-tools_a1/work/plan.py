import geom
from shapely.geometry import box
from shapely.ops import unary_union

interior = geom.outline.buffer(-0.3, join_style=2)
U = interior.difference(geom.core_union)

def area(x0,y0,x1,y1):
    return U.intersection(box(x0,y0,x1,y1)).area

def show(name,x0,y0,x1,y1):
    print(f'{name:28s} box({x0},{y0},{x1},{y1}) usable={area(x0,y0,x1,y1):7.2f}')

print('=== horizontal bands (full width) ===')
show('south y0-13', 0,0,22,13)
show('mid y13-19.3', 0,13,22,19.3)
show('north y19.3-31', 0,19.3,22,31)
print('=== south split ===')
show('south-west x0-11.5 y0-13', 0,0,11.5,13)
show('south-east x11.5-22 y0-13', 11.5,0,22,13)
print('=== west strip ===')
show('west x0-9 y3-21', 0,3,9,21)
show('west x0-9 y13-21', 0,13,9,21)
print('=== north split ===')
show('north-west x0-11 y19.3-31', 0,19.3,11,31)
show('north-east x11-22 y19.3-31', 11,19.3,22,31)
show('north x0-22 y24-31', 0,24,22,31)
print('=== east strip ===')
show('east x15.6-22 y0-15.3', 15.6,0,22,15.3)
show('east x15.6-22 y17.5-31', 15.6,17.5,22,31)
show('east x13.6-22 y19.3-31', 13.6,19.3,22,31)
