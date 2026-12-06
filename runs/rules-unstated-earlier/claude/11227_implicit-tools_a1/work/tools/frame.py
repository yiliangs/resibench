import sys, math, json, zlib, struct
sys.path.insert(0,'/home/agent/work/tools')
from data import D
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
A=math.atan2(7.45,9.67); C,S=math.cos(A),math.sin(A)
def toL(p): x,y=p; return (x*C+y*S, -x*S+y*C)
def toG(p): u,v=p; return (u*C-v*S, u*S+v*C)
def poly_of(pg):
    if isinstance(pg,dict): return Polygon(pg['exterior'],pg.get('holes',[]))
    return Polygon(pg)

def build(lay, glob=False):
    """lay in local coords unless glob. returns rooms dict"""
    tr=(lambda p:p) if glob else toL
    outline=Polygon([tr(p) for p in D['outline']])
    cores=[(c['type'],Polygon([tr(p) for p in c['polygon']])) for c in D['cores']]
    f=lay['facade']
    inner=outline.buffer(-f,join_style='mitre')
    ws=[]
    for w in lay['walls']:
        t=w['thickness']; ls=LineString(w['path'])
        ws.append(ls.buffer(max(t,0.004)/2,cap_style='flat',join_style='mitre'))
    wallU=unary_union(ws)
    coreU=unary_union([c for _,c in cores])
    free=inner.difference(wallU).difference(coreU)
    comps=list(free.geoms) if hasattr(free,'geoms') else [free]
    rooms=[]
    for lb in lay['labels']:
        pt=Point(lb['at'])
        hit=[i for i,c in enumerate(comps) if c.contains(pt)]
        rooms.append((lb,hit[0] if hit else None))
    return dict(outline=outline,inner=inner,cores=cores,wallU=wallU,comps=comps,rooms=rooms,ws=ws)

def write_png(fn,img):
    h,w,_=img.shape
    raw=b''.join(b'\x00'+img[y].tobytes() for y in range(h))
    def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
