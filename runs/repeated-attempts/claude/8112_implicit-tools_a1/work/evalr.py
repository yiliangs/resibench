import json, sys, zlib, struct
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from geo import O, C1, C2
def evaluate(L, verbose=True):
    P=Polygon(O); f=L['facade']
    inner=P.buffer(-f, join_style=2)
    cores=[Polygon(C1),Polygon(C2)]
    wb=[]; zl=[]
    for w in L['walls']:
        ls=LineString(w['path'])
        if w['thickness']==0: zl.append(ls)
        else: wb.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    W=unary_union(wb)
    free=inner.difference(W).difference(unary_union(cores))
    parts=list(free.geoms) if hasattr(free,'geoms') else [free]
    for z in zl:
        np=[]
        for p in parts:
            if p.intersects(z):
                r=split(p,z); np+=list(r.geoms)
            else: np.append(p)
        parts=np
    parts=[p for p in parts if p.area>0.01]
    res=[]; used=set()
    units={}
    for lab in L['labels']:
        pt=Point(lab['at']); hit=[i for i,p in enumerate(parts) if p.contains(pt)]
        if not hit: print('LABEL MISS',lab); continue
        i=hit[0]
        if i in used: print('DOUBLE LABEL',lab)
        used.add(i)
        a=parts[i].area
        u=lab.get('unit','pub')
        units.setdefault(u,[]).append((lab['type'],round(a,2)))
    for i,p in enumerate(parts):
        if i not in used: print('UNLABELED area %.2f at %s'%(p.area, p.representative_point()))
    tot={}
    for u,v in sorted(units.items(), key=lambda x:str(x[0])):
        s=sum(a for _,a in v); tot[u]=s
        if verbose: print(u, round(s,2), v)
    # wall overlap with cores
    for c in cores:
        ov=W.intersection(c).area
        if ov>0.001: print('wall into core', round(ov,3))
    # doors
    for d in L['doors']:
        pt=Point(d['at'])
        near=[i for i,p in enumerate(parts) if p.distance(pt)<0.3]
        labs=[]
        for i in near:
            for lab in L['labels']:
                if parts[i].contains(Point(lab['at'])): labs.append((lab['type'],lab.get('unit','pub')))
        if verbose: print('door',d['kind'],d['at'],labs)
    return parts, units

def png(L, parts, fn, scale=20):
    # rasterize
    import math
    xs=[p[0] for p in O]; ys=[p[1] for p in O]
    W=int(max(xs)*scale)+4; H=int(max(ys)*scale)+4
    img=[[ (255,255,255) for _ in range(W)] for _ in range(H)]
    import random
    random.seed(1)
    cols={}
    from shapely.prepared import prep
    labs=L['labels']
    pal={'living':(250,200,120),'kitchen':(250,150,150),'bedroom':(150,200,250),'bathroom':(150,250,230),'corridor':(220,220,160),'storeroom':(190,160,220),'balcony':(200,255,200)}
    for p in parts:
        c=(120,120,120)
        for lab in labs:
            if p.contains(Point(lab['at'])):
                c=pal[lab['type']]
                if 'unit' not in lab: c=(255,255,0)
                else:
                    k=lab['unit']*12; c=tuple(max(0,min(255,x-k)) for x in c)
        pp=prep(p); minx,miny,maxx,maxy=p.bounds
        for j in range(int(miny*scale),int(maxy*scale)+1):
            for i in range(int(minx*scale),int(maxx*scale)+1):
                if 0<=i<W and 0<=j<H and pp.contains(Point((i+.5)/scale,(j+.5)/scale)):
                    img[H-1-j][i]=c
    for d in L['doors']:
        x,y=d['at']; 
        for j in range(-2,3):
            for i in range(-2,3):
                X=int(x*scale)+i; Y=H-1-int(y*scale)+j
                if 0<=X<W and 0<=Y<H: img[Y][X]=(255,0,0) if d['kind']=='entrance' else (0,0,255)
    raw=b''.join(b'\x00'+bytes([v for px in row for v in px]) for row in img)
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    with open(fn,'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
if __name__=='__main__':
    L=json.load(open(sys.argv[1])); parts,_=evaluate(L)
    if len(sys.argv)>2: png(L,parts,sys.argv[2])
