import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(-2.24,6.46)
c,s=math.cos(-ang),math.sin(-ang)
def tl(p): x,y=p; return (round(c*x-s*y,2), round(s*x+c*y,2))
def tg(p): x,y=p; return (round(c*x+s*y,2), round(-s*x+c*y,2))
