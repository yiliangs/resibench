import zlib, struct, math
import gen
from build import OL, CO, FAC, measure
from shapely.geometry import Point

res,assigned,polys=measure(gen.walls,gen.labels)
lab_of={}
for lab,g,a in assigned:
    if g is not None: lab_of[id(g)]=lab
# local bounds
xs=[p[0] for p in OL.exterior.coords]; ys=[p[1] for p in OL.exterior.coords]
u0,u1=min(xs)-0.3,max(xs)+0.3; v0,v1=min(ys)-0.3,max(ys)+0.3
SC=34
W=int((u1-u0)*SC); H=int((v1-v0)*SC)
def px(u,v): return (int((u-u0)*SC), int((v1-v)*SC))
img=[[ (255,255,255) for _ in range(W)] for _ in range(H)]
def setp(x,y,c):
    if 0<=x<W and 0<=y<H: img[y][x]=c
def fill(poly,c):
    pts=[px(u,v) for u,v in poly.exterior.coords]
    ymin=max(0,min(p[1] for p in pts)); ymax=min(H-1,max(p[1] for p in pts))
    for y in range(ymin,ymax+1):
        xs=[]
        n=len(pts)
        for i in range(n):
            x1,y1=pts[i]; x2,y2=pts[(i+1)%n]
            if (y1<=y<y2) or (y2<=y<y1):
                xs.append(x1+(y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for k in range(0,len(xs)-1,2):
            for x in range(int(xs[k]),int(xs[k+1])+1): setp(x,y,c)
def line(a,b,c,t):
    ax,ay=px(*a); bx,by=px(*b); r=t*SC/2
    dx=bx-ax; dy=by-ay; L=math.hypot(dx,dy); steps=int(L*2)+1
    for i in range(steps+1):
        x=ax+dx*i/steps; y=ay+dy*i/steps
        for ox in range(int(-r),int(r)+1):
            for oy in range(int(-r),int(r)+1):
                if ox*ox+oy*oy<=r*r: setp(int(x+ox),int(y+oy),c)
cols={0:(244,204,204),1:(204,229,255),2:(217,234,211),3:(255,242,204),None:(221,221,221)}
fill(OL,(238,238,238))
fill(CO,(150,150,150))
for g in polys:
    lab=lab_of.get(id(g))
    c=cols.get(lab.get('unit') if lab else None,(255,255,255)) if lab else (250,250,250)
    fill(g,c)
for path,t in gen.walls:
    if t==0:
        for i in range(len(path)-1): line(path[i],path[i+1],(150,150,150),0.03)
    else:
        for i in range(len(path)-1): line(path[i],path[i+1],(30,30,30),t)
# facade inner outline
for i in range(len(OL.exterior.coords)-1):
    line(OL.exterior.coords[i],OL.exterior.coords[i+1],(60,60,60),0.06)
for d in gen.doors:
    c=(200,0,0) if d['kind']=='entrance' else (0,100,200)
    x,y=px(*d['at']); r=int(d['width']*SC/2)
    for ox in range(-r,r+1):
        for oy in range(-r,r+1):
            if abs(ox*ox+oy*oy-r*r)<r*1.5: setp(x+ox,y+oy,c)
for lab in gen.labels:
    x,y=px(*lab['at'])
    for ox in range(-2,3):
        for oy in range(-2,3): setp(x+ox,y+oy,(0,0,0))
# write png
raw=b''.join(b'\x00'+b''.join(bytes(px_) for px_ in row) for row in img)
def chunk(typ,data):
    return struct.pack('>I',len(data))+typ+data+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'
png+=chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))
png+=chunk(b'IDAT',zlib.compress(raw,9))
png+=chunk(b'IEND',b'')
open('floor.png','wb').write(png)
print('wrote floor.png',W,H)
