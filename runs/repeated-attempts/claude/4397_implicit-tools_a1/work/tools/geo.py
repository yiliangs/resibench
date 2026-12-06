import json,math
from shapely.geometry import Polygon
d=json.load(open('/home/agent/work/input.json'))
th=math.radians(9.2); c,s=math.cos(th),math.sin(th)
def L(p):
    x,y=p; return (x*c-y*s+0.42, x*s+y*c-2.61)
def G(p):
    u,v=p; u-=0.42; v+=2.61; return (round(u*c+v*s,2), round(-u*s+v*c,2))
def corepolys():
    out=[]
    for co in d['cores']:
        p=co['polygon']
        if isinstance(p,dict): P=Polygon(p['exterior'],p['holes'])
        else: P=Polygon(p)
        out.append((co['type'],P))
    return out
