import zlib, struct, numpy as np, shapely
def write_png(fn, img):
    h,w,_=img.shape
    raw=b''.join(b'\x00'+img[y].astype(np.uint8).tobytes() for y in range(h))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
def render(fn, layers, bounds, scale=20):
    x0,y0,x1,y1=bounds
    W=int((x1-x0)*scale); H=int((y1-y0)*scale)
    xs=x0+(np.arange(W)+.5)/scale; ys=y1-(np.arange(H)+.5)/scale
    X,Y=np.meshgrid(xs,ys)
    img=np.full((H,W,3),255,dtype=np.uint8)
    for geom,col in layers:
        m=shapely.contains_xy(geom,X,Y)
        img[m]=col
    # grid every 1m
    for gx in range(int(x0),int(x1)+1):
        c=int((gx-x0)*scale)
        if 0<=c<W: img[:,c]=np.minimum(img[:,c],200 if gx%5 else 120)
    for gy in range(int(y0),int(y1)+1):
        r=int((y1-gy)*scale)
        if 0<=r<H: img[r,:]=np.minimum(img[r,:],200 if gy%5 else 120)
    write_png(fn,img)
