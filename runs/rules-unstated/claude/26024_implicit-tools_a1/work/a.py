exec(open('geo.py').read().split("for name")[0])
from shapely.geometry import box
Or=rot(O); Sr=rot(S); shr=rot(sh)
print(Or.area, Sr.area, Polygon(Sr.exterior).area)
for f in [0.3,0.4]:
    inner=Or.buffer(-f,join_style=2)
    free=inner.difference(Polygon(Sr.exterior)).difference(shr)
    print('f',f,inner.area,free.area)
    for nm,b in [('west',box(0,-20,17.95,20)),('eastN',box(17.95,-0.13,30,20)),('eastS',box(17.95,-20,30,-3.43)),('mid',box(21.88,-3.43,30,-0.13)),('notch',box(14.18,-1.51,17.95,20)),('SEw',box(14.18,-20,17.95,-2.84))]:
        print(nm, round(free.intersection(b).area,1))
