import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(8.49,2.82)
c,s=math.cos(ang),math.sin(ang)
# local: a along long axis, b perpendicular (to the left of axis = west-ish)
def tol(p):
    x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def tog(p):
    a,b=p; return (a*c-b*s, a*s+b*c)
