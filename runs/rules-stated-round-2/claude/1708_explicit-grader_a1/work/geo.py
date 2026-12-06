import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.radians(6.85)
c,s=math.cos(th),math.sin(th)
def tl(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def tg(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
