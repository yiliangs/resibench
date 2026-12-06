import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
ox, oy = 21.55, 0.0
dx, dy = -21.55, 25.83
L = math.hypot(dx, dy)
ux, uy = dx/L, dy/L
vx, vy = uy, -ux
def tl(p):
    x, y = p[0]-ox, p[1]-oy
    return (x*ux+y*uy, x*vx+y*vy)
def xy(p):
    u, v = p
    return (ox+u*ux+v*vx, oy+u*uy+v*vy)

outline = Polygon([tl(p) for p in data['outline']])
cores = [Polygon([tl(p) for p in c['polygon']]) for c in data['cores']]
core_union = unary_union(cores)
FAC = 0.3
inner = outline.buffer(-FAC)   # facade inner face approx (buffer rounds corners slightly)
free = inner.difference(core_union)

# bays
bayL = [box(2.9,-2.1,6.31,0), box(11.85,-2.1,15.28,0), box(18.46,-2.1,21.9,0), box(27.41,-2.1,30.82,0)]
bayU = [box(11.73,13.9,13.87,15.1), box(15.83,13.9,17.97,15.1), box(19.93,13.9,22.11,15.1)]

def zone_area(poly):
    return poly.intersection(free).area

# parameters
U1, U2 = 9.0, 26.0
dl, dr = 7.3, 7.3
u2top = 6.44       # unit2 top = shaft line
u0b = 6.775        # unit0 bottom (on shaft top)

# public: two lobbies + stair strips (no connecting spine)
lobL = box(6.6, 4.9, 10.6, 6.46)
stripL = box(6.6, 6.46, 7.8, 10.0)
lobR = box(23.1, 4.9, 25.9, 6.54)
stripR = box(25.86, 6.54, 27.06, 10.0)
public = unary_union([lobL, stripL, lobR, stripR])

# unit zones (before internal walls), intersect free & minus public
z1 = unary_union([box(0,0,U1,dl), box(0,dl,6.6,13.9)]).difference(public)
z2 = box(U1,0,U2,u2top).difference(public)
z3 = unary_union([box(U2,0,33.66,dr), box(27.06,dr,33.66,13.9)]).difference(public)
z0 = box(10.7,u0b,23.05,13.9).difference(public)
z0 = unary_union([z0, box(10.17,u0b,10.7,8.4), box(23.05,u0b,23.62,8.4)])

for name, z, tgt in [('unit0',z0,81),('unit1',z1,99),('unit2',z2,99),('unit3',z3,83)]:
    a = zone_area(z)
    print(f'{name}: zone-free area {a:.1f}  target {tgt}  (internal walls will reduce ~3-5)')
print('public area', zone_area(public))
used = unary_union([z0,z1,z2,z3,public]).intersection(free)
print('free total', free.area, 'used', used.area, 'unused', free.area-used.area)

# grid search
import itertools
def areas(U1,U2,dl,dr):
    lobL = box(6.6,4.9,10.6,6.46); stripL=box(6.6,6.46,7.8,10.0)
    lobR = box(23.1,4.9,25.9,6.54); stripR=box(25.86,6.54,27.06,10.0)
    pub = unary_union([lobL,stripL,lobR,stripR])
    z1 = unary_union([box(0,0,U1,dl), box(0,dl,6.6,13.9)]).difference(pub)
    z2 = box(U1,0,U2,6.44).difference(pub)
    z3 = unary_union([box(U2,0,33.66,dr), box(27.06,dr,33.66,13.9)]).difference(pub)
    z0 = unary_union([box(10.7,6.775,23.05,13.9), box(10.17,6.775,10.7,8.4), box(23.05,6.775,23.62,8.4)]).difference(pub)
    return [zone_area(z) for z in (z0,z1,z2,z3)]
allow=[5,4.5,4.5,4]; tgt=[81,99,99,83]
best=None
for U1 in [9.0,9.5,10.0,10.5]:
  for U2 in [26.0,26.5,27.0,27.5,28.0]:
    for dl in [7.3,8.0,8.7,9.4]:
      for dr in [6.0,6.7,7.3,8.0]:
        a=areas(U1,U2,dl,dr)
        err=sum(((a[i]-allow[i]-tgt[i])/tgt[i])**2 for i in range(4))
        if best is None or err<best[0]:
            best=(err,U1,U2,dl,dr,a)
print('BEST', best)
