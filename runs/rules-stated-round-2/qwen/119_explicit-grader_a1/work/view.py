import math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from raster import Canvas
from geom import OUTLINE, CORES, INPUT

SCALE=16; PAD=24
minx,miny,maxx,maxy = OUTLINE.bounds
W=int((maxx-minx)*SCALE+2*PAD); H=int((maxy-miny)*SCALE+2*PAD)
def T(p):
    return (PAD+(p[0]-minx)*SCALE, H-PAD-(p[1]-miny)*SCALE)
def Ti(p):
    return (int(round(T(p)[0])), int(round(T(p)[1])))

def draw_geom(cv,g,fill=None,stroke=(60,60,60),width=1):
    if g.is_empty: return
    geoms=list(g.geoms) if g.geom_type in ('MultiPolygon','GeometryCollection','MultiLineString','MultiPoint') else [g]
    for gg in geoms:
        if gg.geom_type=='Polygon':
            if fill: cv.fill_poly([Ti(p) for p in gg.exterior.coords],fill)
            for r in [gg.exterior]+list(gg.interiors):
                pts=[Ti(p) for p in r.coords]
                for a,b in zip(pts,pts[1:]): cv.line(a,b,stroke,width)
        elif gg.geom_type in ('LineString','LinearRing'):
            pts=[Ti(p) for p in gg.coords]
            for a,b in zip(pts,pts[1:]): cv.line(a,b,stroke,width)
        elif gg.geom_type=='Point':
            x,y=Ti(gg.coords[0]); cv.line((x-2,y),(x+2,y),stroke,2); cv.line((x,y-2),(x,y+2),stroke,2)

def base():
    cv=Canvas(W,H)
    # grid
    for gx in range(math.ceil(minx/5)*5, math.floor(maxx/5)*5+1,5):
        cv.line(Ti((gx,miny)),Ti((gx,maxy)),(225,225,225),1)
        cv.text(Ti((gx,miny))[0]-3, H-PAD+6, str(gx),(150,150,150))
    for gy in range(math.ceil(miny/5)*5, math.floor(maxy/5)*5+1,5):
        cv.line(Ti((minx,gy)),Ti((maxx,gy)),(225,225,225),1)
        cv.text(2, Ti((minx,gy))[1]-3, str(gy),(150,150,150))
    draw_geom(cv,OUTLINE,fill=(238,238,250),stroke=(40,40,40),width=2)
    for c,t in zip(CORES,INPUT['cores']):
        col={'staircase':(250,170,170),'elevator':(160,200,250),'shaft':(170,170,170)}[t['type']]
        draw_geom(cv,c,fill=col,stroke=(60,60,60),width=1)
    return cv

if __name__=='__main__':
    cv=base(); cv.save('plate.png'); print('plate.png',W,H)
