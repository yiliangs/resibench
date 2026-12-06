import json,math,re,zlib,struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
txt=open('prompt.md').read()
D=json.loads(re.search(r'\{"floor_id".*\}\]\}',txt).group(0))
A=math.radians(37.5); c,s=math.cos(A),math.sin(A)
OX,OY=12.3,-10.27
def toL(p): return (p[0]*c+p[1]*s-OX, -p[0]*s+p[1]*c-OY)
def toW(p):
    x,y=p[0]+OX,p[1]+OY
    return (round(x*c-y*s,2), round(x*s+y*c,2))
OUT=Polygon(D['outline'])
OUTL=Polygon([toL(p) for p in D['outline']])
CORES=[Polygon(co['polygon']) for co in D['cores']]
CORESL=[Polygon([toL(p) for p in co['polygon']]) for co in D['cores']]

def build(F, walls, labels, doors, world=True):
    """walls: list of (path, t) in world coords"""
    band=OUT.difference(OUT.buffer(-F,join_style=2))
    wg=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in walls if t>0]
    solid=unary_union([band]+wg+CORES)
    free=OUT.difference(solid)
    # zero walls split
    zl=[LineString(p) for p,t in walls if t==0]
    if zl:
        free=free.difference(unary_union([z.buffer(0.001,cap_style=2) for z in zl]))
    polys=list(free.geoms) if hasattr(free,'geoms') else [free]
    return polys
def png(fn, layers, W=900):
    # layers: list of (geom, rgb); world coords
    minx,miny,maxx,maxy=OUT.bounds
    sc=W/(maxx-minx); H=int((maxy-miny)*sc)+1
    xs=minx+(np.arange(W)+0.5)/sc; ys=maxy-(np.arange(H)+0.5)/sc
    X,Y=np.meshgrid(xs,ys)
    img=np.full((H,W,3),255,np.uint8)
    for g,col in layers:
        m=shapely.contains_xy(g,X,Y)
        img[m]=col
    raw=b''.join(b'\x00'+img[i].tobytes() for i in range(H))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
