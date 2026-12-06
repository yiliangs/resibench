import json,sys,math,zlib,struct
import numpy as np
import shapely
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize,split
inp=json.load(open('input.json'))
def poly(p):
    if isinstance(p,dict): return Polygon(p['exterior'],p['holes'])
    return Polygon(p)
outline=Polygon(inp['outline'])
cores=[(c['type'],Polygon(poly(c['polygon']).exterior)) for c in inp['cores']]

def build(L):
    f=L['facade']
    inner=outline.buffer(-f,join_style=2)
    band=outline.difference(inner)
    walls=[]; zero=[]
    for w in L['walls']:
        ls=LineString(w['path'])
        if w['thickness']<=0: zero.append(ls)
        else: walls.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    wallu=unary_union(walls+[band]+[c for _,c in cores])
    free=outline.difference(wallu)
    # split by zero lines
    pieces=list(free.geoms) if hasattr(free,'geoms') else [free]
    if zero:
        res=[]
        lines=unary_union([p.boundary for p in pieces]+zero)
        polys=list(polygonize(lines))
        for pg in polys:
            rp=pg.representative_point()
            if free.contains(rp): res.append(pg)
        pieces=res
    pieces=[p for p in pieces if p.area>0.01]
    return free,pieces,wallu
def main(fn,png):
    L=json.load(open(fn))
    free,pieces,wallu=build(L)
    lab=[None]*len(pieces)
    for l in L['labels']:
        pt=Point(l['at']); hit=[i for i,p in enumerate(pieces) if p.contains(pt)]
        if not hit: print('LABEL IN NO SPACE',l); continue
        i=hit[0]
        if lab[i]: print('DOUBLE LABEL',l,lab[i])
        lab[i]=l
    areas={}
    for i,p in enumerate(pieces):
        if lab[i] is None: print('UNLABELLED piece area %.2f at %s'%(p.area,p.representative_point().coords[0])); continue
        u=lab[i].get('unit','pub'); areas.setdefault(u,[]).append((lab[i]['type'],round(p.area,1)))
    for u in sorted(areas,key=str):
        tot=sum(a for _,a in areas[u]); tgt=inp['programme'][u]['net_area'] if u!='pub' else 0
        print(u, 'tot %.1f target %s'%(tot,tgt), areas[u])
    # render
    W=1000; minx,miny,maxx,maxy=outline.bounds; sc=(W-20)/max(maxx-minx,maxy-miny)
    H=int((maxy-miny)*sc)+20; Wd=int((maxx-minx)*sc)+20
    xs=(np.arange(Wd)-10)/sc+minx; ys=maxy-(np.arange(H)-10)/sc
    X,Y=np.meshgrid(xs,ys)
    img=np.full((H,Wd,3),255,np.uint8)
    pal=[(230,120,120),(120,200,120),(120,140,230),(230,200,90),(200,120,220),(90,210,210)]
    def fill(g,col):
        m=shapely.contains_xy(g,X,Y); img[m]=col
    for i,p in enumerate(pieces):
        l=lab[i]
        if l is None: col=(255,0,0)
        elif 'unit' not in l: col=(200,200,200)
        else:
            b=np.array(pal[l['unit']%6]); t=l['type']
            k={'living':1.0,'bedroom':0.8,'kitchen':0.9,'bathroom':0.6,'corridor':1.15,'storeroom':0.5,'dining':0.95,'balcony':1.2}[t]
            col=tuple(np.clip(b*k,0,255).astype(int))
        fill(p,col)
    fill(wallu,(40,40,40))
    for t,c in cores: fill(c,(0,0,0) if t!='staircase' else (90,60,30))
    for d in L['doors']:
        p=Point(d['at']).buffer(d['width']/2)
        fill(p.intersection(wallu.buffer(0.01)),(255,255,0) if d['kind']=='room' else (255,0,255))
    for l in L['labels']:
        x,y=l['at']; i=int((maxy-y)*sc+10); j=int((x-minx)*sc+10); img[max(i-2,0):i+3,max(j-2,0):j+3]=(0,0,0)
    raw=b''.join(b'\x00'+img[r].tobytes() for r in range(H))
    def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(png,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',Wd,H,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
