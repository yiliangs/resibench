import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
# find dominant angle
import collections
c=collections.Counter()
for i in range(len(O)):
    a=O[i];b=O[(i+1)%len(O)]
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    c[round(ang,1)]+=L
#print(c.most_common(5))
th=math.radians(32.4)
C,S=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (round(x*C+y*S,2), round(-x*S+y*C,2))
def toG(p): u,v=p; return (round(u*C-v*S,2), round(u*S+v*C,2))
if __name__=='__main__':
    print([toL(p) for p in O])
    for c in d['cores']:
        print(c['type'],[toL(p) for p in c['polygon']])
