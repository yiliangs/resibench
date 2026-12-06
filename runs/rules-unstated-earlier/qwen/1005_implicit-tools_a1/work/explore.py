import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from geom import OUTLINE, CORES, CORE_U

inner = OUTLINE.buffer(-0.3, join_style=2)
F = inner.difference(CORE_U)

def halfplane(p1, p2, keep_left=True):
    # big polygon on one side of line p1->p2
    (x1,y1),(x2,y2) = p1,p2
    dx,dy = x2-x1, y2-y1
    L = (dx*dx+dy*dy)**0.5
    nx,ny = -dy/L, dx/L
    if not keep_left: nx,ny = -nx,-ny
    B = 200
    pts = [(x1-dx/L*B, y1-dy/L*B),(x2+dx/L*B, y2+dy/L*B),
           (x2+dx/L*B+nx*B, y2+dy/L*B+ny*B),(x1-dx/L*B+nx*B, y1-dy/L*B+ny*B)]
    return Polygon(pts)

def area(g):
    return round(g.area,2)

# East wing: east of stair east edges. Line along (17.2,7.39)->(17.67,8.89) extended? 
# Try: unit1 = F east of polyline through stair east side, plus south-of-stair strip.
# Region south of staircase: below line (10.39,9.54)->(17.2,7.39) approx, east of x=11
south_strip = F.intersection(halfplane((10.39,9.54),(17.2,7.39), keep_left=False))
print("south of stair line, all:", area(south_strip))
for g in (south_strip.geoms if hasattr(south_strip,'geoms') else [south_strip]):
    print("  comp", area(g), g.bounds)

# East of stair: line (17.67,8.89)->(16.77,15.25) direction along strip east edge (15.02,9.72)->(16.77,15.25)
east = F.intersection(halfplane((15.02,9.72),(16.77,15.25), keep_left=False))
print("east of strip line:", area(east))
for g in (east.geoms if hasattr(east,'geoms') else [east]):
    print("  comp", area(g), g.bounds)

# North-west arm: north of line (1.96,11.85)->(11.33,12.4)
nw = F.intersection(halfplane((1.96,11.85),(11.33,12.4), keep_left=True))
print("NW of line:", area(nw))
for g in (nw.geoms if hasattr(nw,'geoms') else [nw]):
    print("  comp", area(g), g.bounds)

# Southwest: south of that line, west of x=10.2
sw = F.intersection(halfplane((1.96,11.85),(11.33,12.4), keep_left=False)).intersection(box(-1,-1,10.2,20))
print("SW:", area(sw))
for g in (sw.geoms if hasattr(sw,'geoms') else [sw]):
    print("  comp", area(g), g.bounds)
