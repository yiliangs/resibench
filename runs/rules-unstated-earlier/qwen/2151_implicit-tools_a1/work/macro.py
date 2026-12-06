import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from layout_engine import R, clip, FREE, INNER, CORES
import geom
from render import make_transform, base, draw_geom
from raster import Canvas

X0 = 8.6; X2 = 22.4; X1 = 15.79; X3 = 24.72; XB = 23.6
def P(*rects): return clip(unary_union(rects))

macros = [
 (None,'corridor', P(R(0.3,6.96,6.26,11.80),R(6.26,8.66,7.07,11.80),R(6.26,7.16,18.75,8.66),
                     R(7.07,8.66,12.94,10.17),R(12.94,8.66,18.42,10.1),R(15.36,10.1,18.42,12.34)), (255,235,180)),
 (0,'unit0', P(R(0.3,0.3,X0,6.96)), (210,235,210)),
 (2,'unit2', P(R(X0,0.3,X2,6.96)), (210,225,245)),
 (1,'unit1', P(R(0.3,12.34,X1,17.26),R(0.3,17.26,9.54,18.11),R(0.3,11.80,7.07,12.34),
               R(7.07,11.57,15.26,12.34),R(12.94,10.1,15.26,12.34)), (245,220,220)),
 (3,'unit3', P(R(X1,12.34,26.34,17.26),R(20.85,6.96,26.34,12.34),R(X3,0.3,26.34,6.96)), (235,220,245)),
 (2,'balcony2', P(R(X2,0.3,XB,6.96)), (230,245,230)),
 (3,'balcony3', P(R(XB,0.3,X3,6.96)), (230,230,245)),
]

T,W,H,bb = make_transform()
cv = Canvas(W,H)
base(cv,T,W,H,bb)
draw_geom(cv,T,INNER, fill=(250,250,250), stroke=(0,0,0), sw=2)
for u,nm,g,col in macros:
    draw_geom(cv,T,g, fill=col, stroke=(80,80,80), sw=1)
    c=g.representative_point(); a,b=T(c.x,c.y)
    cv.text(a-10,b-5,nm,(0,0,0),2)
for t,p in geom.CORES_L:
    draw_geom(cv,T,p, fill=(150,150,150), stroke=(0,0,0), sw=1)
cv.save('/home/agent/work/macro.png')
for u,nm,g,col in macros: print(nm, round(g.area,2))
used=unary_union([g for _,_,g,_ in macros])
print('unused', round(FREE.difference(used).area,2))
