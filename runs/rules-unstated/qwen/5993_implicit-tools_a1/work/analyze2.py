from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize, split as ssplit
import numpy as np

FAC = 0.3
usable = OUTLINE.buffer(-FAC)

def make_corr(sc, half=0.7):
    C = [L(sc,0.9), L(sc,20.6), U(sc,20.0), U(sc,0.9)]
    band = LineString(C).buffer(half, cap_style=2, join_style=2)
    land2 = Polygon([L(sc+half,9.6), L(14.34,9.6), L(14.34,11.7), L(sc+half,11.7)])
    land1 = Polygon([U(sc+half,9.5), U(13.42,9.5), U(13.42,11.7), U(sc+half,11.7)])
    return unary_union([band, land2, land1])

for sc in [9.7, 9.5, 9.9]:
    corr = make_corr(sc)
    west_edge = sc-0.7
    west_poly = Polygon([L(west_edge,-1), L(west_edge,20.6), U(west_edge,20.0), U(west_edge,-1), U(-5,-1), U(-5,25), L(-5,25), L(-5,-1)])
    west = usable.intersection(west_poly)
    east = usable.difference(corr).difference(CORE_U).difference(west)
    print(f"sc={sc} west={west.area:.1f} east={east.area:.1f} corr={corr.area:.1f}")
    # east zones
    line_s = LineString([L(-5,9.6), L(30,9.6)])
    line_n = LineString([U(-5,9.5), U(30,9.5)])
    parts=[]
    for g in ssplit(east, line_s).geoms:
        parts += list(ssplit(g, line_n).geoms)
    big = sorted([g for g in parts if g.area>5], key=lambda g:-g.area)
    for g in big:
        c=g.centroid.coords[0]; ls,lt=toL(c); us,ut=toU(c)
        print(f"   east zone {g.area:6.1f}  L({ls:.1f},{lt:.1f}) U({us:.1f},{ut:.1f})")
