import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
data = json.load(open('/home/agent/work/input.json'))
ox, oy = 21.55, 0.0
dx, dy = -21.55, 25.83
L = math.hypot(dx, dy); ux, uy = dx/L, dy/L; vx, vy = uy, -ux
def tl(p):
    x,y=p[0]-ox,p[1]-oy; return (x*ux+y*uy, x*vx+y*vy)
outline = Polygon([tl(p) for p in data['outline']])
cores = [Polygon([tl(p) for p in c['polygon']]) for c in data['cores']]
free = outline.buffer(-0.3).difference(unary_union(cores))
def za(p): return p.intersection(free).area
lobL=box(6.6,4.9,10.6,6.46); stripL=box(6.6,6.46,7.8,10.0)
lobR=box(23.1,4.9,25.9,6.54); stripR=box(25.86,6.54,27.06,10.0)
pub=unary_union([lobL,stripL,lobR,stripR])
def model(U1,U2):
    z1=box(0,0,U1,13.9).difference(pub)
    z2=box(U1,0,U2,6.44).difference(pub)
    z3=box(U2,0,33.66,13.9).difference(pub)
    z0=unary_union([box(10.7,6.775,23.05,13.9),box(10.17,6.775,10.7,8.4),box(23.05,6.775,23.62,8.4)]).difference(pub)
    return [za(z) for z in (z0,z1,z2,z3)]
for U1,U2 in [(10,27),(10,26),(9.5,26.5),(10.5,27),(10,25.5),(9.5,25.5)]:
    a=model(U1,U2)
    print(U1,U2,[round(x,1) for x in a], 'net~',[round(a[i]-[5,5,4.5,4][i],1) for i in range(4)])
