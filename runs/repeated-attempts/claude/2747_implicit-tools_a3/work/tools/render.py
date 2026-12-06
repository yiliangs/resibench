import zlib, struct, numpy as np, shapely
from shapely.geometry import Polygon, MultiPolygon
def png(arr, fn):
    h,w,_=arr.shape
    raw=b''.join(b'\x00'+arr[i].astype(np.uint8).tobytes() for i in range(h))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
class Canvas:
    def __init__(s,xmin,xmax,ymin,ymax,scale=40):
        s.xmin,s.ymax,s.sc=xmin,ymax,scale
        s.w=int((xmax-xmin)*scale); s.h=int((ymax-ymin)*scale)
        s.img=np.full((s.h,s.w,3),255,np.uint8)
        jj,ii=np.meshgrid(np.arange(s.w),np.arange(s.h))
        s.X=xmin+(jj+0.5)/scale; s.Y=ymax-(ii+0.5)/scale
    def fill(s,geom,col):
        if geom.is_empty: return
        m=shapely.contains_xy(geom,s.X,s.Y); s.img[m]=col
    def dot(s,x,y,col,r=3):
        j=int((x-s.xmin)*s.sc); i=int((s.ymax-y)*s.sc)
        s.img[max(0,i-r):i+r+1,max(0,j-r):j+r+1]=col
    def grid(s,step=1.0,col=(225,225,225)):
        import math
        for k in range(int(math.floor(s.xmin)),int(s.xmin+s.w/s.sc)+1):
            j=int((k-s.xmin)*s.sc)
            if 0<=j<s.w: s.img[:,j]=np.minimum(s.img[:,j],col)
        for k in range(int(s.ymax-s.h/s.sc)-1,int(s.ymax)+1):
            i=int((s.ymax-k)*s.sc)
            if 0<=i<s.h: s.img[i,:]=np.minimum(s.img[i,:],col)
    def save(s,fn): png(s.img,fn)
