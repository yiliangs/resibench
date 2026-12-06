import zlib, struct, math

FONT = {
 '0':["111","101","101","101","111"],'1':["010","110","010","010","111"],
 '2':["111","001","111","100","111"],'3':["111","001","111","001","111"],
 '4':["101","101","111","001","001"],'5':["111","100","111","001","111"],
 '6':["111","100","111","101","111"],'7':["111","001","010","010","010"],
 '8':["111","101","111","101","111"],'9':["111","101","111","001","111"],
 'L':["100","100","100","100","111"],'K':["101","101","110","101","101"],
 'B':["110","101","110","101","110"],'D':["110","101","101","101","110"],
 'C':["111","100","100","100","111"],'S':["111","100","111","001","111"],
 'T':["111","010","010","010","010"],'A':["010","101","111","101","101"],
 'E':["111","100","111","100","111"],'W':["101","101","101","111","101"],
 ' ':["000","000","000","000","000"],'.':["000","000","000","000","010"],
 'U':["101","101","101","101","111"],'N':["101","111","111","101","101"],
 'I':["111","010","010","010","111"],'T':["111","010","010","010","010"],
}

class Canvas:
    def __init__(self, w, h, bg=(255,255,255)):
        self.w=w; self.h=h
        self.px=bytearray(bg*(w*h))
    def set(self,x,y,c):
        if 0<=x<self.w and 0<=y<self.h:
            i=(y*self.w+x)*3
            self.px[i]=c[0]; self.px[i+1]=c[1]; self.px[i+2]=c[2]
    def fill_poly(self, pts, c):
        if len(pts)<3: return
        ys=[p[1] for p in pts]
        y0=max(0,int(math.floor(min(ys)))); y1=min(self.h-1,int(math.ceil(max(ys))))
        n=len(pts)
        for y in range(y0,y1+1):
            yc=y+0.5; xs=[]
            for i in range(n):
                x_a,y_a=pts[i]; x_b,y_b=pts[(i+1)%n]
                if (y_a<=yc<y_b) or (y_b<=yc<y_a):
                    xs.append(x_a+(yc-y_a)*(x_b-x_a)/(y_b-y_a))
            xs.sort()
            for k in range(0,len(xs)-1,2):
                xa=int(math.ceil(xs[k])); xb=int(math.floor(xs[k+1]))
                for x in range(xa,xb+1): self.set(x,y,c)
    def line(self,a,b,c,width=1):
        dx=b[0]-a[0]; dy=b[1]-a[1]; L=math.hypot(dx,dy)
        steps=max(1,int(L*2))
        r=width/2
        for s in range(steps+1):
            t=s/steps; x=a[0]+dx*t; y=a[1]+dy*t
            for ox in range(int(-r),int(r)+1):
                for oy in range(int(-r),int(r)+1):
                    if ox*ox+oy*oy<=r*r+0.5:
                        self.set(int(x+ox),int(y+oy),c)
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
    def save(self,path):
        def chunk(typ,data):
            return struct.pack('>I',len(data))+typ+data+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
        raw=b''.join(b'\x00'+bytes(self.px[y*self.w*3:(y+1)*self.w*3]) for y in range(self.h))
        png=b'\x89PNG\r\n\x1a\n'
        png+=chunk(b'IHDR',struct.pack('>IIBBBBB',self.w,self.h,8,2,0,0,0))
        png+=chunk(b'IDAT',zlib.compress(raw,9))
        png+=chunk(b'IEND',b'')
        open(path,'wb').write(png)
