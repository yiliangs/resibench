import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(-1.96,-1.29)  # direction of staircase long edge
ux,uy=math.cos(ang),math.sin(ang)
if uy<0: ux,uy=-ux,-uy
print('u',ux,uy, math.degrees(math.atan2(uy,ux)))
O=(10.12,0.0)
def loc(p):
    dx,dy=p[0]-O[0],p[1]-O[1]
    return (round(dx*uy-dy*ux,2)*-1, round(dx*ux+dy*uy,2))
def show(name,pts):
    print(name,[loc(p) for p in pts])
show('outline',d['outline'])
for c in d['cores']: show(c['type'],c['polygon'])
