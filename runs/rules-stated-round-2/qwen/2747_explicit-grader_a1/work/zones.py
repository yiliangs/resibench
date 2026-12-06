import json
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
f=json.load(open('frame.json'))
out=Polygon(f['outline'])
cores=[(c['type'],Polygon(c['polygon'])) for c in f['cores']]
coreU=unary_union([p for t,p in cores])
FAC=0.2
inter=out.buffer(-FAC)
usable=inter.difference(coreU)
print('usable total', round(usable.area,2))

def zone(x0,x1,y0,y1,name):
    z=box(x0,y0,x1,y1).intersection(usable)
    print(f'{name}: x[{x0},{x1}] y[{y0},{y1}] area={z.area:.2f}')
    return z

# main slab interior approx x[1.6,36.85] y[0.43,13.98]
zone(1.6,10.98,0.43,13.98,'LEFT full')
zone(27.40,36.85,0.43,13.98,'RIGHT full')
zone(10.98,17.94,0.43,6.52,'SOUTH-MID-LEFT')
zone(20.43,27.40,0.43,6.52,'SOUTH-MID-RIGHT')
zone(10.98,27.40,8.56,13.98,'NORTH-MID (above shafts)')
zone(10.98,21.95,7.94,13.98,'NORTH-MID-LEFT incl shaftzone')
zone(23.27,27.40,7.94,13.98,'NORTH-MID-RIGHT incl shaftzone')
# balcony bumps
zone(0.0,1.4,2.17,4.75,'BALCONY left')
zone(6.87,13.63,14.18,15.37,'BALCONY topA')
zone(15.84,22.55,14.17,15.37,'BALCONY topB')
zone(24.70,31.49,14.18,15.35,'BALCONY topC')
zone(37.05,38.49,2.20,4.77,'BALCONY right')
print('stair band south face y6.52 x10.98-27.4; leg x17.94-20.43')
