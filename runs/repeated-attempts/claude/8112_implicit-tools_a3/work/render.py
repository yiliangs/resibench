import numpy as np, zlib, struct
from shapely.geometry import Polygon, MultiPolygon
from shapely import contains_xy
def write_png(fn, img):
    h,w,_=img.shape
    raw=b''.join(b'\x00'+img[y].tobytes() for y in range(h))
    def chunk(t,d): c=struct.pack('>I',len(d))+t+d; return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
    open(fn,'wb').write(png)
def render(fn, layers, bounds, scale=40):
    # layers: list of (geom, rgb)
    minx,miny,maxx,maxy=bounds
    W=int((maxx-minx)*scale); H=int((maxy-miny)*scale)
    img=np.full((H,W,3),255,np.uint8)
    xs=minx+(np.arange(W)+0.5)/scale; ys=maxy-(np.arange(H)+0.5)/scale
    X,Y=np.meshgrid(xs,ys)
    for g,c in layers:
        m=contains_xy(g,X,Y)
        img[m]=c
    write_png(fn,img)
