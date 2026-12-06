import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.atan2(-1.87,4.65)
c,s=math.cos(th),math.sin(th)
O=(15.28,0.0)
def tl(p):  # world->local
    x,y=p[0]-O[0],p[1]-O[1]; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def tw(p):
    u,v=p; return (round(O[0]+u*c-v*s,2), round(O[1]+u*s+v*c,2))
if __name__=='__main__':
    print(math.degrees(th))
    print([tl(p) for p in d['outline']])
    for k in d['cores']: print(k['type'],[tl(p) for p in k['polygon']])
    print(Polygon(d['outline']).area)
