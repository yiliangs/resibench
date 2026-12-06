import math, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import sys; sys.path.insert(0,'/home/agent/work')
from data import D
TH=math.atan2(17.58,4.36); A=math.pi/2-TH; C,S=math.cos(A),math.sin(A)
def rot(p): x,y=p; return (C*x-S*y, S*x+C*y)
def unrot(p): X,Y=p; return (C*X+S*Y, -S*X+C*Y)
def core_polys():
    out=[]
    for c in D['cores']:
        pg=c['polygon']
        if isinstance(pg,dict): out.append((c['type'],Polygon(pg['exterior'],pg.get('holes',[]))))
        else: out.append((c['type'],Polygon(pg)))
    return out
OUT=Polygon(D['outline'])
OUTR=Polygon([rot(p) for p in D['outline']])
