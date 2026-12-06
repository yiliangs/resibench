import json,math
from inp import d
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import shapely.affinity as A
TH=36.03884927623838; t=math.radians(TH); OX,OY=7.85,-7.09
def toL(p):
    x,y=p; X=x*math.cos(t)+y*math.sin(t); Y=-x*math.sin(t)+y*math.cos(t); return (X-OX,Y-OY)
def toG(p):
    X,Y=p[0]+OX,p[1]+OY; return (X*math.cos(t)-Y*math.sin(t), X*math.sin(t)+Y*math.cos(t))
outL=Polygon([toL(p) for p in d['outline']])
coresL=[(c['type'],Polygon([toL(p) for p in c['polygon']])) for c in d['cores']]
def build(lay, local=True):
    f=lay['facade']
    out=outL if local else Polygon(d['outline'])
    cores=[c for _,c in coresL] if local else [Polygon(c['polygon']) for c in d['cores']]
    inner=out.buffer(-f,join_style=2)
    ws=[]
    for w in lay['walls']:
        if w['thickness']<=0: 
            ws.append(LineString(w['path']).buffer(0.001,cap_style=2,join_style=2)); continue
        ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    W=unary_union(ws)
    free=inner.difference(W).difference(unary_union(cores))
    polys=list(free.geoms) if hasattr(free,'geoms') else [free]
    rooms=[]
    for p in polys:
        labs=[l for l in lay['labels'] if p.contains(Point(l['at']))]
        rooms.append((p,labs))
    return out,inner,W,cores,rooms
