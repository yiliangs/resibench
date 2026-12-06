import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(1.95,12.11)  # rotate by +ang to align
c,s=math.cos(ang),math.sin(ang)
def rot(p): x,y=p; return (round(c*x-s*y,2), round(s*x+c*y,2))
def unrot(p): x,y=p; return (c*x+s*y, -s*x+c*y)
O=[rot(p) for p in d['outline']]
cores=[(k['type'],[rot(p) for p in k['polygon']]) for k in d['cores']]
if __name__=='__main__':
    print(math.degrees(ang))
    print(O)
    for t,p in cores: print(t,p)
    print(Polygon(O).area, Polygon(O).bounds)
