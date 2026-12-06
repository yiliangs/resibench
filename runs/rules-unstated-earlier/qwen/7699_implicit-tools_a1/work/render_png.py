import json, math, zlib, struct
import harness as H
design=json.load(open('/home/agent/work/design_ts.json'))
layout=H.build(design)
rooms=H.extract_rooms(layout); ar=H.assign(rooms,layout['labels'])
sc=12; Wd=int(33*sc); Hd=int(50*sc)
buf=bytearray([255])*(Wd*Hd*3)
def px(x,y,c):
    if 0<=x<Wd and 0<=y<Hd:
        i=(y*Wd+x)*3; buf[i]=c[0]; buf[i+1]=c[1]; buf[i+2]=c[2]
def X(x): return x*sc
def Y(y): return Hd-y*sc
def fillpoly(pts,c):
    ys=[p[1] for p in pts]; y0=max(0,int(min(ys))); y1=min(Hd-1,int(max(ys))+1)
    n=len(pts)
    for y in range(y0,y1+1):
        xs=[]
        for i in range(n):
            a=pts[i]; b=pts[(i+1)%n]
            if (a[1]<=y<b[1]) or (b[1]<=y<a[1]):
                xs.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
        xs.sort()
        for k in range(0,len(xs)-1,2):
            for x in range(max(0,int(xs[k])),min(Wd-1,int(xs[k+1]))+1):
                px(x,y,c)
def thickline(a,b,th,c):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1
    nx,ny=-dy/L*th/2,dx/L*th/2
    fillpoly([(a[0]+nx,a[1]+ny),(b[0]+nx,b[1]+ny),(b[0]-nx,b[1]-ny),(a[0]-nx,a[1]-ny)],c)
cols={0:(207,232,255),1:(216,245,208),2:(255,230,199)}
# rooms
for p,lab in ar:
    if lab:
        u=lab.get('unit'); c=cols.get(u,(238,238,238))
        fillpoly([(X(x),Y(y)) for x,y in p.exterior.coords],c)
# cores
for typ,cp in H.CORES:
    fillpoly([(X(x),Y(y)) for x,y in cp.exterior.coords],(150,150,150))
# walls
for w in layout['walls']:
    pts=[(X(x),Y(y)) for x,y in w['path']]
    if w['thickness']>0:
        for i in range(len(pts)-1):
            thickline(pts[i],pts[i+1],max(w['thickness']*sc,1.5),(0,0,0))
    else:
        for i in range(len(pts)-1):
            thickline(pts[i],pts[i+1],1,(0,0,255))
# doors
for d in layout['doors']:
    x,y=X(d['at'][0]),Y(d['at'][1]); c=(255,0,0) if d['kind']=='entrance' else (0,160,0)
    fillpoly([(x+3,y),(x,y+3),(x-3,y),(x,y-3)],c)
# outline
ox=[(X(x),Y(y)) for x,y in H.OUTLINE.exterior.coords]
for i in range(len(ox)-1):
    thickline(ox[i],ox[i+1],2,(0,0,0))
def png(buf,w,h):
    raw=b''.join(b'\x00'+bytes(buf[y*w*3:(y+1)*w*3]) for y in range(h))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
open('/home/agent/work/layout.png','wb').write(png(buf,Wd,Hd))
print('wrote layout.png',Wd,Hd)
