import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
import shapely

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) for c in data['cores']]
COREU = unary_union(CORES)
ANG = math.radians(33.3)
C, S = math.cos(ANG), math.sin(ANG)
def w(u, v):
    return (u*C - v*S, u*S + v*C)
def f(x, y):
    return (x*C + y*S, -x*S + y*C)
def polyA(uvs):
    return Polygon([w(u, v) for u, v in uvs])
def clip(p):
    return p.intersection(OUT).difference(COREU)
def area(p):
    return clip(p).area
def halfNE(K):
    return polyA([(K+200, -200), (K-200, 200), (K+200, 200)])
def halfSW(K):
    return polyA([(K+200, -200), (K-200, 200), (K-200, -200)])
WREG = polyA([(12,-30),(26.53,-30),(26.53,25),(12,25)])
MREG = polyA([(26.53,-30),(41.43,-30),(41.43,25),(26.53,25)])
EREG = polyA([(41.43,-30),(55,-30),(55,5),(41.43,5)])
