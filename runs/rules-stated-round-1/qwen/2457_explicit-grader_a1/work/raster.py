import zlib, struct, math

class Canvas:
    def __init__(self, w, h, bg=(255,255,255)):
        self.w=w; self.h=h
        self.buf=bytearray(bg*(w*h))
    def px(self,x,y,c):
        if 0<=x<self.w and 0<=y<self.h:
            i=(y*self.w+x)*3
            self.buf[i]=c[0]; self.buf[i+1]=c[1]; self.buf[i+2]=c[2]
    def fill_poly(self, pts, c):
        if len(pts)<3: return
        ys=[p[1] for p in pts]
        y0=max(0,int(math.floor(min(ys)))); y1=min(self.h-1,int(math.ceil(max(ys))))
        n=len(pts)
        for y in range(y0,y1+1):
            yc=y+0.5; xs=[]
            for i in range(n):
                x1,y1=pts[i]; x2,y2=pts[(i+1)%n]
                if (y1<=yc<y2) or (y2<=yc<y1):
                    xs.append(x1+(yc-y1)*(x2-x1)/(y2-y1))
            xs.sort()
            for k in range(0,len(xs)-1,2):
                xa=int(math.ceil(xs[k])); xb=int(math.floor(xs[k+1]))
                for x in range(xa,xb+1): self.px(x,y,c)
    def line(self,p1,p2,t,c):
        x1,y1=p1; x2,y2=p2
        dx=x2-x1; dy=y2-y1; L=math.hypot(dx,dy)
        if L==0: return
        nx=-dy/L*t/2; ny=dx/L*t/2
        self.fill_poly([(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)],c)
    def disc(self,x,y,r,c):
        for yy in range(int(y-r),int(y+r)+1):
            for xx in range(int(x-r),int(x+r)+1):
                if (xx-x)**2+(yy-y)**2<=r*r: self.px(xx,yy,c)
    def save(self,fname):
        def chunk(typ,data):
            return struct.pack('>I',len(data))+typ+data+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
        raw=b''.join(b'\x00'+bytes(self.buf[y*self.w*3:(y+1)*self.w*3]) for y in range(self.h))
        png=b'\x89PNG\r\n\x1a\n'
        png+=chunk(b'IHDR',struct.pack('>IIBBBBB',self.w,self.h,8,2,0,0,0))
        png+=chunk(b'IDAT',zlib.compress(raw,9))
        png+=chunk(b'IEND',b'')
        open(fname,'wb').write(png)
