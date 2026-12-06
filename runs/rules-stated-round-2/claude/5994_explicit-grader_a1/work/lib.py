import json, math, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
import shapely
D=json.load(open('/home/agent/work/input.json'))
ANG=26.45
def to_local(g): return affinity.rotate(g,-ANG,origin=(0,0))
def to_global(g): return affinity.rotate(g,ANG,origin=(0,0))
A=math.radians(ANG); C,S=math.cos(A),math.sin(A)
def pg(p):  # local point -> global
    return [round(p[0]*C-p[1]*S,2), round(p[0]*S+p[1]*C,2)]
def pl(p):
    return (p[0]*C+p[1]*S, -p[0]*S+p[1]*C)
OUT_G=Polygon(D['outline'])
OUT=to_local(OUT_G)
CORES=[]
for c in D['cores']:
    p=c['polygon']
    if isinstance(p,dict): P=Polygon(p['exterior'],p.get('holes',[]))
    else: P=Polygon(p)
    CORES.append((c['type'],to_local(Polygon(P.exterior))))
def png(fn, layers, bounds=None, scale=20):
    # layers: list of (geom, (r,g,b))
    minx,miny,maxx,maxy = bounds or OUT.bounds
    minx-=1;miny-=1;maxx+=1;maxy+=1
    W=int((maxx-minx)*scale); H=int((maxy-miny)*scale)
    img=np.full((H,W,3),255,np.uint8)
    xs=minx+(np.arange(W)+.5)/scale; ys=maxy-(np.arange(H)+.5)/scale
    X,Y=np.meshgrid(xs,ys)
    for g,col in layers:
        if g.is_empty: continue
        m=shapely.contains_xy(g,X,Y)
        img[m]=col
    # grid lines every 1m light
    for gx in range(int(minx),int(maxx)+1):
        i=int((gx-minx)*scale)
        if 0<=i<W: img[:,i]=np.minimum(img[:,i], 200 if gx%5 else 120)
    for gy in range(int(miny),int(maxy)+1):
        j=int((maxy-gy)*scale)
        if 0<=j<H: img[j,:]=np.minimum(img[j,:], 200 if gy%5 else 120)
    raw=b''.join(b'\x00'+img[r].tobytes() for r in range(H))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    with open(fn,'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
