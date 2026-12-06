import numpy as np, zlib, struct
import shapely
from shapely.geometry import Polygon, MultiPolygon
FONT={'0':'111101101101111','1':'010110010010111','2':'111001111100111','3':'111001111001111','4':'101101111001001',
'5':'111100111001111','6':'111100111101111','7':'111001001001001','8':'111101111101111','9':'111101111001111',
'.':'000000000000010','-':'000000111000000',' ':'0'*15}
for c,s in zip('abcdefghijklmnopqrstuvwxyz',[
'010101111101101','110101110101110','111100100100111','110101101101110','111100110100111','111100110100100','111100101101111','101101111101101','111010010010111','001001001101111','101101110101101','100100100100111','101111111101101','110101101101101','111101101101111','111101111100100','111101101111001','110101110101101','111100111001111','111010010010010','101101101101111','101101101101010','101101111111101','101101010101101','101101111010010','111001010100111']): FONT[c]=s
class Img:
    def __init__(s,bounds,res=20,pad=1):
        x0,y0,x1,y1=bounds; s.x0=x0-pad; s.y1=y1+pad; s.res=res
        s.W=int((x1-x0+2*pad)*res); s.H=int((y1-y0+2*pad)*res)
        s.a=np.full((s.H,s.W,3),255,np.uint8)
        xs=s.x0+(np.arange(s.W)+.5)/res; ys=s.y1-(np.arange(s.H)+.5)/res
        s.X,s.Y=np.meshgrid(xs,ys)
    def fill(s,g,col):
        if g.is_empty: return
        minx,miny,maxx,maxy=g.bounds
        c0=max(0,int((minx-s.x0)*s.res)-1); c1=min(s.W,int((maxx-s.x0)*s.res)+2)
        r0=max(0,int((s.y1-maxy)*s.res)-1); r1=min(s.H,int((s.y1-miny)*s.res)+2)
        m=shapely.contains_xy(g,s.X[r0:r1,c0:c1],s.Y[r0:r1,c0:c1])
        s.a[r0:r1,c0:c1][m]=col
    def text(s,x,y,t,col=(0,0,0),sc=2):
        c=int((x-s.x0)*s.res)-len(t)*2*sc; r=int((s.y1-y)*s.res)-3*sc
        for ch in str(t).lower():
            f=FONT.get(ch,FONT[' '])
            for i in range(5):
                for j in range(3):
                    if f[i*3+j]=='1':
                        rr=r+i*sc; cc=c+j*sc
                        if 0<=rr<s.H-sc and 0<=cc<s.W-sc: s.a[rr:rr+sc,cc:cc+sc]=col
            c+=4*sc
    def grid(s,step=1):
        for gx in np.arange(np.ceil(s.x0),s.x0+s.W/s.res,step):
            c=int((gx-s.x0)*s.res); s.a[:,c]=np.minimum(s.a[:,c],(220 if gx%5 else 160))
        for gy in np.arange(np.floor(s.y1),s.y1-s.H/s.res,-step):
            r=int((s.y1-gy)*s.res); 
            if 0<=r<s.H: s.a[r,:]=np.minimum(s.a[r,:],(220 if gy%5 else 160))
    def save(s,fn):
        raw=b''.join(b'\x00'+s.a[r].tobytes() for r in range(s.H))
        def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
        open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',s.W,s.H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
