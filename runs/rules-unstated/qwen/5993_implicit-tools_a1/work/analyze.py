from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize, split
import numpy as np

FAC = 0.3
usable = OUTLINE.buffer(-FAC)
print("usable area", round(usable.area,2))

# corridor centerline
C = [L(10.6,0.9), L(10.6,20.6), U(10.6,20.0), U(10.6,0.9)]
band = LineString(C).buffer(0.7, cap_style=2, join_style=2)
# landings
land2 = Polygon([L(11.3,9.6), L(14.34,9.6), L(14.34,11.7), L(11.3,11.7)])
land1 = Polygon([U(11.3,9.5), U(13.42,9.5), U(13.42,11.7), U(11.3,11.7)])
corr = unary_union([band, land2, land1])
print("corridor area", round(corr.area,2))
print("core union area", round(CORE_U.area,2))

# west strip: left of corridor west edge. Build as polygon.
# west edge polyline s=9.9
we = [L(9.9,-1), L(9.9,20.6), U(9.9,20.0), U(9.9,-1)]
# close along far west
west_poly = Polygon([L(9.9,-1), L(9.9,20.6), U(9.9,20.0), U(9.9,-1), U(-5,-1), U(-5,25), L(-5,25), L(-5,-1)])
west = usable.intersection(west_poly)
east = usable.difference(corr).difference(CORE_U).difference(west)
print("west usable", round(west.area,2))
print("east usable", round(east.area,2))
print("sum west+east+corr+core", round(west.area+east.area+corr.area+CORE_U.area,2))

# split east into south/middle/north by cross walls at t1=9.6 (lower) and t2=9.5 (upper)
# south east: t1 < 9.6
def halfL(t, side):  # side -1 => t< t0
    p0 = L(-5, t); p1 = L(30, t)
    return p0,p1
# use shapely split by lines
from shapely.ops import split as ssplit
line_s = LineString([L(-5,9.6), L(30,9.6)])
line_n = LineString([U(-5,9.5), U(30,9.5)])
east_parts = ssplit(east, line_s)
tmp=[]
for g in east_parts.geoms:
    tmp += list(ssplit(g, line_n).geoms)
# classify by centroid chainage
for g in tmp:
    c = g.centroid.coords[0]
    ls,lt = toL(c); us,ut = toU(c)
    print("east part area", round(g.area,2), "centroid L", round(ls,1), round(lt,1), "U", round(us,1), round(ut,1))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(10,14))
def plot(poly, **kw):
    if poly.is_empty: return
    geoms = list(poly.geoms) if poly.geom_type=="MultiPolygon" else [poly]
    for g in geoms:
        x,y=g.exterior.xy; ax.plot(x,y,**kw)
plot(OUTLINE, color="k", lw=2)
plot(usable, color="gray", lw=0.5, ls=":")
plot(corr, color="blue", lw=1.5)
for c in CORES: plot(c, color="red", lw=1.5)
plot(west, color="green", lw=0.8)
plot(east, color="orange", lw=0.8)
ax.set_aspect("equal"); ax.grid(True, alpha=0.3)
fig.savefig("plate.png", dpi=110, bbox_inches="tight")
print("saved plate.png")
