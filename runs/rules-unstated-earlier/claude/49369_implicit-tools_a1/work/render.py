import zlib, struct, numpy as np
from shapely import contains_xy
def png(fname, layers, bounds, scale=20):
    x0,y0,x1,y1=bounds
    W=int((x1-x0)*scale); H=int((y1-y0)*scale)
    img=np.full((H,W,3),255,np.uint8)
    xs=x0+(np.arange(W)+0.5)/scale; ys=y1-(np.arange(H)+0.5)/scale
    X,Y=np.meshgrid(xs,ys)
    for geom,col in layers:
        m=contains_xy(geom,X,Y)
        img[m]=col
    raw=b''.join(b'\x00'+img[i].tobytes() for i in range(H))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fname,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
