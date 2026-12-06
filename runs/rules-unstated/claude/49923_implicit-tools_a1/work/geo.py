import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(4.6,3.22)
c,s=math.cos(ang),math.sin(ang)
O=(12.34,0.0)
def tol(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (round(x*c+y*s,2), round(-x*s+y*c,2))
def tog(p):
    u,v=p
    return (round(O[0]+u*c-v*s,2), round(O[1]+u*s+v*c,2))
