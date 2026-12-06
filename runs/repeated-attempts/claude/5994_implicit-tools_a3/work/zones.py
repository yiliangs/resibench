from data import D
from frames import rot
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
F=0.4
o=Polygon(D['outline']); I=o.buffer(-F,join_style=2)
cores=unary_union([Polygon(c['polygon']['exterior'] if isinstance(c['polygon'],dict) else c['polygon']) for c in D['cores']])
I=I.difference(cores.buffer(0.15,join_style=2))
def S(*pts): return Polygon([rot(p,26.5) for p in pts])
def N(*pts): return Polygon([rot(p,21.3) for p in pts])
def Sb(x0,y0,x1,y1): return S((x0,y0),(x1,y0),(x1,y1),(x0,y1))
def Nb(x0,y0,x1,y1): return N((x0,y0),(x1,y0),(x1,y1),(x0,y1))
# bend: south half = below line through global W(7.82,18.29) E(26.53,27.0) extended
import math
W=(7.82,18.29);E=(26.53,27.0)
d=(E[0]-W[0],E[1]-W[1])
far=lambda p,s: (p[0]+s*d[0],p[1]+s*d[1])
south=Polygon([far(W,-2),far(E,2),(far(E,2)[0]+30,far(E,2)[1]-60),(far(W,-2)[0]+0,far(W,-2)[1]-60)])
south=Polygon([far(W,-1),far(E,1),(60,-20),(-20,-20)])
north=Polygon([far(W,-1),far(E,1),(60,80),(-20,80)])
print('south',I.intersection(south).area,'north',I.intersection(north).area)
print('bend line in S frame', rot(W,-26.5), rot(E,-26.5), ' N frame', rot(W,-21.3), rot(E,-21.3))
