import zlib, struct
from build_full import full
from check import build
from frame import outline_f
from shapely.geometry import Point
from shapely.prepared import prep

W,L,D = full()
comps,faces,solid = build(W)
ps = prep(solid)
po = prep(outline_f)
SC=10
Wd=int(53*SC); Hd=int(28*SC)
px=bytearray([255,255,255]*Wd*Hd)
def setp(x,y,r,g,b):
    if 0<=x<Wd and 0<=y<Hd:
        i=(y*Wd+x)*3; px[i]=r;px[i+1]=g;px[i+2]=b
for yy in range(Hd):
    v=(Hd-yy)/SC
    for xx in range(Wd):
        u=xx/SC
        p=Point(u,v)
        if not po.covers(p):
            continue
        if ps.covers(p):
            setp(xx,yy,40,40,40)
        else:
            setp(xx,yy,235,235,235)
# doors
for d in D:
    u,v=d['at']; x=int(u*SC); y=int(Hd-v*SC)
    col=(220,0,0) if d['kind']=='entrance' else (0,90,220)
    for dx in range(-2,3):
        for dy in range(-2,3):
            setp(x+dx,y+dy,*col)
# labels
for l in L:
    u,v=l['at']; x=int(u*SC); y=int(Hd-v*SC)
    for dx in range(-1,2):
        for dy in range(-1,2):
            setp(x+dx,y+dy,0,150,0)
def png(w,h,rgb):
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    raw=b''.join(b'\x00'+bytes(rgb[y*w*3:(y+1)*w*3]) for y in range(h))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
            +chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
open('layout.png','wb').write(png(Wd,Hd,px))
print('png written',Wd,Hd)
