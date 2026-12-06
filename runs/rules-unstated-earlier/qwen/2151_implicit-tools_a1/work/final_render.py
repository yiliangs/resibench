import design as D
import layout_engine as E
import check as C
import geom
from render import make_transform, base, draw_geom
from raster import Canvas
from shapely.geometry import Point, LineString

walls=E.build_walls(); polys=E.compute_rooms(walls); lab=C.assign_labels(polys)
T,W,H,bb=make_transform()
cv=Canvas(W,H)
base(cv,T,W,H,bb)
draw_geom(cv,T,E.INNER, fill=(252,252,252), stroke=(0,0,0), sw=2)
UCOL={0:(210,235,210),1:(245,220,220),2:(210,225,245),3:(235,220,245),None:(255,235,180)}
for k,p in enumerate(polys):
    u,t=lab[k] if lab[k] else (None,'?')
    col=UCOL.get(u,(230,230,230))
    if t=='balcony': col=(225,245,225)
    draw_geom(cv,T,p, fill=col, stroke=(70,70,70), sw=1)
    c=p.representative_point(); a,b=T(c.x,c.y)
    nm={'living':'LIV','bedroom':'BED','kitchen':'KIT','bathroom':'BTH','corridor':'HALL','storeroom':'STO','dining':'DIN','balcony':'BAL','?':'?'}[t]
    cv.text(a-12,b-12,nm,(0,0,0),2)
    cv.text(a-12,b+2,str(round(p.area,1)),(60,60,60),2)
for t,p in geom.CORES_L:
    draw_geom(cv,T,p, fill=(150,150,150), stroke=(0,0,0), sw=1)
for (x,y,wd,kind) in D.DOORS:
    a,b=T(x,y)
    cv.rect(a-3,b-3,a+4,b+4,(200,0,0) if kind=='entrance' else (0,0,200))
cv.save('/home/agent/work/final.png')
print('saved')
