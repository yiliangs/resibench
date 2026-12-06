import json, math
from shapely.geometry import Polygon, box
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(4.63,6.09)
c,s=math.cos(ang),math.sin(ang)
def toL(p): return (p[0]*c+p[1]*s, -p[0]*s+p[1]*c)
def toG(p): return (round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2))
OL=Polygon([toL(p) for p in d['outline']])
IN=OL.buffer(-0.3,join_style=2)
cores=[Polygon([toL(p) for p in co['polygon']]) for co in d['cores']]
