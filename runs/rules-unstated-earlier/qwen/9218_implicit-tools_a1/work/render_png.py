import json, zlib, struct
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
FAC=lay['facade']
outline=Polygon(data['outline'])
interior=outline.buffer(-FAC, join_style=2)
cores=[]
for c in data['cores']:
    pg=c['polygon']
    cores.append(Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg))
core_union=unary_union(cores)
wgs=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in lay['walls'] if w['thickness']>0]
wall_union=unary_union(wgs)
free=interior.difference(core_union).difference(wall_union)
spaces=[g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>0.05]
assign={}
for lab in lay['labels']:
    pt=Point(lab['at'])
    for i,sp in enumerate(spaces):
        if sp.contains(pt): assign[i]=lab
minx,miny,maxx,maxy=outline.bounds
S=22; PAD=15
W=int((maxx-minx)*S+2*PAD); H=int((maxy-miny)*S+2*PAD)
fb=[[(255,255,255) for _ in range(W)] for _ in range(H)]
def X(x): return PAD+(x-minx)*S
def Y(y): return H-PAD-(y-miny)*S
def fill(poly, color):
    rings=[poly.exterior]+list(poly.interiors)
    ys=[Y(y) for x,y in poly.exterior.coords]
    y0=max(0,int(min(ys))); y1=min(H-1,int(max(ys))+1)
    for py in range(y0,y1+1):
        yc=maxy-(py-PAD)/S
        xs=[]
        for ring in rings:
            cs=list(ring.coords)
            for i in range(len(cs)-1):
                x1,y1=cs[i]; x2,y2=cs[i+1]
                if (y1<=yc<y2) or (y2<=yc<y1):
                    xs.append(X(x1+(yc-y1)*(x2-x1)/(y2-y1)))
        xs.sort()
        for k in range(0,len(xs)-1,2):
            a=max(0,int(xs[k])); b=min(W-1,int(xs[k+1]))
            for px in range(a,b+1): fb[py][px]=color
col={0:(207,227,255),1:(214,245,214),2:(255,230,204),'pub':(235,235,235)}
# facade band light gray
fill(interior,(245,245,245))
for i,sp in enumerate(spaces):
    a=assign.get(i); u=a.get('unit','pub') if a else None
    fill(sp,col.get(u,(247,247,247)))
for c in cores: fill(c,(130,130,130))
for g in (wall_union.geoms if isinstance(wall_union,MultiPolygon) else [wall_union]):
    fill(g,(30,30,30))
for d in lay['doors']:
    x,y=d['at']; px=int(X(x)); py=int(Y(y))
    c=(220,0,0) if d['kind']=='entrance' else (0,150,0)
    for dy in range(-2,3):
        for dx in range(-2,3):
            if 0<=py+dy<H and 0<=px+dx<W: fb[py+dy][px+dx]=c
raw=b''.join(b'\x00'+b''.join(bytes(px) for px in row) for row in fb)
def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
open('/home/agent/work/plan.png','wb').write(png)
print('wrote plan.png',W,H)
