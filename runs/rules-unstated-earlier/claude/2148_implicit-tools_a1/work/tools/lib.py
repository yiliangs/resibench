import json, math, zlib, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
ANG=39.98
d=json.load(open('/home/agent/work/input.json'))
a=math.radians(-ANG);C,S=math.cos(a),math.sin(a)
def R(p): return (p[0]*C-p[1]*S,p[0]*S+p[1]*C)
def Ri(p): return (round(p[0]*C+p[1]*S,2), round(-p[0]*S+p[1]*C,2))
def poly(pts):
    return Polygon(pts)
def build(layout, rotated=True):
    """layout in original coords"""
    O=Polygon(d['outline'])
    f=layout['facade']
    inner=O.buffer(-f,join_style=2)
    cores=[Polygon(c['polygon']) for c in d['cores']]
    bands=[]
    for w in layout['walls']:
        pts=w['path']; t=w['thickness']
        if t<=0: t=0.002
        ls=LineString(pts)
        bands.append(ls.buffer(t/2,cap_style=2,join_style=2))
    W=unary_union(bands+cores)
    sp=inner.difference(W)
    geoms=list(sp.geoms) if hasattr(sp,'geoms') else [sp]
    return O,inner,cores,bands,geoms
def png(fn, layers, bounds, scale=25):
    minx,miny,maxx,maxy=bounds
    w=int((maxx-minx)*scale); h=int((maxy-miny)*scale)
    img=np.full((h,w,3),255,np.uint8)
    xs=minx+(np.arange(w)+0.5)/scale; ys=maxy-(np.arange(h)+0.5)/scale
    X,Y=np.meshgrid(xs,ys)
    for g,col in layers:
        m=shapely.contains_xy(g,X,Y)
        img[m]=col
    raw=b''.join(b'\x00'+img[i].tobytes() for i in range(h))
    def chunk(t,data): return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
