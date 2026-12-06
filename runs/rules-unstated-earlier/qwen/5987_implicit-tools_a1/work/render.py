import math, zlib, struct
import numpy as np

class Canvas:
    def __init__(self, bounds, scale=30, pad=30):
        x0,y0,x1,y1 = bounds
        self.x0,self.y0 = x0,y0
        self.scale = scale
        self.W = int(math.ceil((x1-x0)*scale))+2*pad
        self.H = int(math.ceil((y1-y0)*scale))+2*pad
        self.pad = pad
        self.img = np.full((self.H,self.W,3),255,np.uint8)
    def tx(self,x): return self.pad+(x-self.x0)*self.scale
    def ty(self,y): return self.H-self.pad-(y-self.y0)*self.scale
    def px(self,x,y):
        return int(round(self.tx(x))), int(round(self.ty(y)))
    def fill_poly(self, pts, color):
        # pts in world coords; scanline fill
        P = np.array([(self.tx(x),self.ty(y)) for x,y in pts])
        ymin = max(0,int(P[:,1].min())); ymax=min(self.H-1,int(P[:,1].max()))
        n=len(P)
        col=np.array(color,np.uint8)
        for yy in range(ymin,ymax+1):
            yc=yy+0.5
            xs=[]
            for i in range(n):
                x1,y1=P[i]; x2,y2=P[(i+1)%n]
                if (y1<=yc<y2) or (y2<=yc<y1):
                    t=(yc-y1)/(y2-y1)
                    xs.append(x1+t*(x2-x1))
            xs.sort()
            for k in range(0,len(xs)-1,2):
                a=int(math.ceil(xs[k])); b=int(math.floor(xs[k+1]))
                if b>=a:
                    self.img[yy,a:b+1]=col
    def stroke_poly(self, pts, color, w=1):
        n=len(pts)
        for i in range(n):
            self.line(pts[i],pts[(i+1)%n],color,w)
    def line(self,a,b,color,w=1):
        ax,ay=self.tx(a[0]),self.ty(a[1]); bx,by=self.tx(b[0]),self.ty(b[1])
        r=w/2.0
        xmin=max(0,int(min(ax,bx)-r-1)); xmax=min(self.W-1,int(max(ax,bx)+r+1))
        ymin=max(0,int(min(ay,by)-r-1)); ymax=min(self.H-1,int(max(ay,by)+r+1))
        if xmax<xmin or ymax<ymin: return
        ys,xs=np.mgrid[ymin:ymax+1,xmin:xmax+1]
        dx,dy=bx-ax,by-ay
        L2=dx*dx+dy*dy
        if L2==0:
            t=np.zeros_like(xs,dtype=float)
        else:
            t=((xs-ax)*dx+(ys-ay)*dy)/L2
            t=np.clip(t,0,1)
        px=ax+t*dx; py=ay+t*dy
        d2=(xs-px)**2+(ys-py)**2
        mask=d2<=r*r
        self.img[ymin:ymax+1,xmin:xmax+1][mask]=np.array(color,np.uint8)
    def dot(self,p,color,r=3):
        cx,cy=self.tx(p[0]),self.ty(p[1])
        xmin=max(0,int(cx-r)); xmax=min(self.W-1,int(cx+r))
        ymin=max(0,int(cy-r)); ymax=min(self.H-1,int(cy+r))
        ys,xs=np.mgrid[ymin:ymax+1,xmin:xmax+1]
        mask=(xs-cx)**2+(ys-cy)**2<=r*r
        self.img[ymin:ymax+1,xmin:xmax+1][mask]=np.array(color,np.uint8)
    FONT={
      '0':["111","101","101","101","111"],'1':["010","110","010","010","111"],
      '2':["111","001","111","100","111"],'3':["111","001","111","001","111"],
      '4':["101","101","111","001","001"],'5':["111","100","111","001","111"],
      '6':["111","100","111","101","111"],'7':["111","001","001","001","001"],
      '8':["111","101","111","101","111"],'9':["111","101","111","001","111"],
      '-':["000","000","111","000","000"],'.':["000","000","000","000","010"],
      ' ':["000","000","000","000","000"],
      'L':["100","100","100","100","111"],'K':["101","110","100","110","101"],
      'B':["110","101","110","101","110"],'W':["101","101","111","111","101"],
      'C':["111","100","100","100","111"],'S':["111","100","111","001","111"],
      'D':["110","101","101","101","110"],'U':["101","101","101","101","111"],
    }
    def text(self,p,s,color=(0,0,0),px=2):
        x,y=self.tx(p[0]),self.ty(p[1])
        col=np.array(color,np.uint8)
        cx=x
        for ch in str(s):
            g=self.FONT.get(ch.upper(),self.FONT[' '])
            for r in range(5):
                for c in range(3):
                    if g[r][c]=='1':
                        x0=int(cx+c*px); y0=int(y+r*px)
                        if 0<=y0<self.H and 0<=x0<self.W:
                            self.img[y0:y0+px,x0:x0+px]=col
            cx+=4*px
    def grid(self,step=2,color=(225,225,225)):
        x0=self.x0; y0=self.y0
        gx=math.floor(self.x0/step)*step
        while gx<=self.x0+(self.W-2*self.pad)/self.scale:
            self.line((gx,self.y0),(gx,self.y0+(self.H-2*self.pad)/self.scale),color,1)
            gx+=step
        gy=math.floor(self.y0/step)*step
        while gy<=self.y0+(self.H-2*self.pad)/self.scale:
            self.line((self.x0,gy),(self.x0+(self.W-2*self.pad)/self.scale,gy),color,1)
            gy+=step
    def save(self,fname):
        H,W,_=self.img.shape
        raw=b''.join(b'\x00'+self.img[y].tobytes() for y in range(H))
        def chunk(typ,data):
            c=struct.pack('>I',len(data))+typ+data
            c+=struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
            return c
        sig=b'\x89PNG\r\n\x1a\n'
        ihdr=struct.pack('>IIBBBBB',W,H,8,2,0,0,0)
        png=sig+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
        open(fname,'wb').write(png)
