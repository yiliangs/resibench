import json, math, sys
from data import D, toL, toW
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
F=0.3
P=Polygon([toL(p) for p in D['outline']])
FC=P.buffer(-F/2, join_style=2)   # facade centreline region
walls=[]; labels=[]; doors=[]
def clipF(path):
    ls=LineString(path); g=ls.intersection(FC)
    if g.geom_type=='MultiLineString': g=max(g.geoms,key=lambda x:x.length)
    return [tuple(c) for c in g.coords]
def W(path,t=0.12,clip=False):
    if clip: path=clipF(path)
    walls.append((path,t))
def Z(path): walls.append((path,0))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def DR(at,w=0.8,kind='room'): doors.append((at,w,kind))
S=-3; N=14
PT=0.25
# ---------- cores rings
def ring(pts): W(pts+[pts[0]],0.25)
ring([(8.208,4.66),(9.46,4.66),(9.46,5.04),(11.035,5.04),(11.035,9.742),(8.208,9.742)])
exec(open('units.py').read())
exec(open('units2.py').read())
