import json, math
from shapely.geometry import Polygon
data = json.load(open('/home/agent/work/input.json'))
# long axis ~116deg, width axis ~26deg
th = math.radians(26.0)
cu, su = math.cos(th), math.sin(th)      # width direction u
cv, sv = math.cos(th+math.pi/2), math.sin(th+math.pi/2)  # length v
def to_local(p):
    return (p[0]*cu+p[1]*su, p[0]*cv+p[1]*sv)
def to_world(u,v):
    return (u*cu+v*cv, u*su+v*sv)
ol = [to_local(p) for p in data['outline']]
us=[p[0] for p in ol]; vs=[p[1] for p in ol]
print('u range', min(us), max(us), 'width', max(us)-min(us))
print('v range', min(vs), max(vs), 'len', max(vs)-min(vs))
print('outline local:')
for p in ol: print(f'  ({p[0]:.2f}, {p[1]:.2f})')
for c in data['cores']:
    cl=[to_local(p) for p in c['polygon']]
    cu2=[p[0] for p in cl]; cv2=[p[1] for p in cl]
    print(c['type'],'u',round(min(cu2),2),round(max(cu2),2),'v',round(min(cv2),2),round(max(cv2),2))
