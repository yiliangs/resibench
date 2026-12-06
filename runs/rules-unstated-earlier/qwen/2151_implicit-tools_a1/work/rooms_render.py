import design as D
import layout_engine as E
import geom
from render import make_transform, base, draw_geom
from raster import Canvas
from shapely.geometry import Point

walls = E.build_walls()
polys = E.compute_rooms(walls)
T,W,H,bb = make_transform()
cv = Canvas(W,H)
base(cv,T,W,H,bb)
draw_geom(cv,T,E.INNER, fill=(250,250,250), stroke=(0,0,0), sw=2)
import hashlib
for p in polys:
    col = tuple(120+int(hashlib.md5(str(p.bounds).encode()).hexdigest()[i:i+2],16)%120 for i in (0,2,4))
    draw_geom(cv,T,p, fill=col, stroke=(60,60,60), sw=1)
    c=p.representative_point(); a,b=T(c.x,c.y)
    cv.text(a-12,b-5,str(round(p.area,1)),(0,0,0),2)
for t,p in geom.CORES_L:
    draw_geom(cv,T,p, fill=(150,150,150), stroke=(0,0,0), sw=1)
cv.save('/home/agent/work/rooms.png')
print('polys',len(polys))
