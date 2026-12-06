import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(45.29,15.07)
c,s=math.cos(ang),math.sin(ang)
O=(11.59,0.0)
def tl(p):  # global->local: u along long axis, v perpendicular (to the left = west side positive)
    x,y=p[0]-O[0],p[1]-O[1]
    return (x*c+y*s, -x*s+y*c)
def tg(p):
    u,v=p
    return (O[0]+u*c-v*s, O[1]+u*s+v*c)
