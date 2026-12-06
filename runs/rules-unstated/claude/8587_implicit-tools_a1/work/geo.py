import json, math
from shapely.geometry import Polygon, LineString, Point
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(-3.11,10.07)
c,s=math.cos(-ang),math.sin(-ang)
OX,OY=4.79,-13.58
def tol(p):
    x,y=p[0]*c - p[1]*s, p[0]*s+p[1]*c
    return (x+OX,y+OY)
def tog(p):
    x,y=p[0]-OX,p[1]-OY
    return (x*c + y*s, -x*s + y*c)
OUT=Polygon([tol(p) for p in d['outline']])
CORES=[(co['type'],Polygon([tol(p) for p in co['polygon']])) for co in d['cores']]
