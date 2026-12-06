import zlib, struct, math

FONT = {
 '0':["111","101","101","101","111"],'1':["010","110","010","010","111"],
 '2':["111","001","111","100","111"],'3':["111","001","111","001","111"],
 '4':["101","101","111","001","001"],'5':["111","100","111","001","111"],
 '6':["111","100","111","101","111"],'7':["111","001","010","010","010"],
 '8':["111","101","111","101","111"],'9':["111","101","111","001","111"],
 '-':["000","000","111","000","000"],'.':["000","000","000","000","010"],
 'L':["100","100","100","100","111"],'K':["101","101","110","101","101"],
 'B':["110","101","110","101","110"],'C':["111","100","100","100","111"],
 'S':["111","100","111","001","111"],'D':["110","101","101","101","110"],
 'W':["101","101","101","111","101"],'T':["111","010","010","010","010"],
 'U':["101","101","101","101","111"],' ':["000","000","000","000","000"],
}

class Canvas:
    def __init__(self, w, h, bg=(255,255,255)):
        self.w=w; self.h=h
        self.px=bytearray(bytes(bg)*w*h)
    def set(self,x,y,c):
        x=int(x); y=int(y)
        if 0<=x<self.w and 0<=y<self.h:
            i=(y*self.w+x)*3
            self.px[i]=c[0]; self.px[i+1]=c[1]; self.px[i+2]=c[2]
    def fill_poly(self, pts, c):
        # pts in pixel coords, scanline
        ys=[p[1] for p in pts]
        y0=max(0,int(math.floor(min(ys)))); y1=min(self.h-1,int(math.ceil(max(ys))))
        n=len(pts)
        for y in range(y0,y1+1):
            yc=y+0.5; xs=[]
            for i in range(n):
                x1,y1_=pts[i]; x2,y2_=pts[(i+1)%n]
                if (y1_<=yc<y2_) or (y2_<=yc<y1_):
                    xs.append(x1+(yc-y1_)*(x2-x1)/(y2_-y1_))
            xs.sort()
            for k in range(0,len(xs)-1,2):
                a=int(math.ceil(xs[k]-0.5)); b=int(math.floor(xs[k+1]-0.5))
                for x in range(max(0,a),min(self.w-1,b)+1):
                    self.set(x,y,c)
    def line(self, p0, p1, c, w=1):
        x0,y0=p0; x1,y1=p1
        L=math.hypot(x1-x0,y1-y0)
        steps=max(1,int(L*2))
        for i in range(steps+1):
            t=i/steps
            x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
            r=w/2
            for dx in range(int(math.floor(x-r)),int(math.ceil(x+r))+1):
                for dy in range(int(math.floor(y-r)),int(math.ceil(y+r))+1):
                    if (dx+0.5-x)**2+(dy+0.5-y)**2 <= r*r+0.3:
                        self.set(dx,dy,c)
    def rect(self,x0,y0,x1,y1,c):
        for y in range(int(y0),int(y1)):
            for x in range(int(x0),int(x1)):
                self.set(x,y,c)
    def text(self,x,y,s,c,scale=1):
        cx=x
        for ch in s.upper():
            g=FONT.get(ch,FONT[' '])
            for ry,row in enumerate(g):
                for rx,v in enumerate(row):
                    if v=='1':
                        for sy in range(scale):
                            for sx in range(scale):
                                self.set(cx+rx*scale+sx, y+ry*scale+sy, c)
            cx+=4*scale
    def png(self,path):
        def chunk(t,d):
            return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
        raw=b''.join(b'\x00'+bytes(self.px[y*self.w*3:(y+1)*self.w*3]) for y in range(self.h))
        data=b'\x89PNG\r\n\x1a\n'
        data+=chunk(b'IHDR',struct.pack('>IIBBBBB',self.w,self.h,8,2,0,0,0))
        data+=chunk(b'IDAT',zlib.compress(raw,6))
        data+=chunk(b'IEND',b'')
        open(path,'wb').write(data)
