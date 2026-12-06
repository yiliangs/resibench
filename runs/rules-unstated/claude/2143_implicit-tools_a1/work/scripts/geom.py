import json, math, sys
sys.path.insert(0,'/home/agent/work')
from inp import D
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
a=math.atan2(8.84,10.73); c,s=math.cos(a),math.sin(a)
def toL(p): x,y=p; return (x*c+y*s, -x*s+y*c)
def toG(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
def corepoly(k):
    p=k['polygon']
    if isinstance(p,dict): return Polygon(p['exterior'],p.get('holes',[]))
    return Polygon(p)
