import json, math
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
outline = data['outline']
n=len(outline)
# weighted mean direction mod 90 around 70.9
sx=sy=0
for i in range(n):
    x1,y1=outline[i]; x2,y2=outline[(i+1)%n]
    dx,dy=x2-x1,y2-y1
    L=math.hypot(dx,dy)
    a=math.degrees(math.atan2(dy,dx))%90
    if 65<a<77:
        w=L
        sx+=w*math.cos(math.radians(4*a)); sy+=w*math.sin(math.radians(4*a))
theta=math.degrees(math.atan2(sy,sx))/4
print('theta mod90', theta)
th=math.radians(theta-90)  # u axis along ~ -19.07
U=(math.cos(th),math.sin(th)); V=(-math.sin(th),math.cos(th))
def loc(p):
    return (round(p[0]*U[0]+p[1]*U[1],3), round(p[0]*V[0]+p[1]*V[1],3))
print('U',U,'V',V)
print('OUTLINE local:')
for p in outline: print(loc(p))
print('CORES local:')
for c in data['cores']:
    print(c['type'], [loc(p) for p in c['polygon']])
    print('  area', Polygon(c['polygon']).area)
