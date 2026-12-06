import json, math, sys, zlib, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from geo import *

def wall_geom(path,t):
    if t<=0: return None
    ls=LineString(path)
    return ls.buffer(t/2, cap_style='flat', join_style='mitre', mitre_limit=10)

def build(design):
    fac=design['facade']
    interior=OUT.buffer(-fac, join_style='mitre')
    ws=[wall_geom(w['path'],w['thickness']) for w in design['walls']]
    solid=unary_union([w for w in ws if w is not None]+[c for _,c in CORES])
    free=interior.difference(solid)
    zl=[LineString(w['path']) for w in design['walls'] if w['thickness']==0]
    if zl:
        lines=unary_union([free.boundary]+zl)
        polys=[p for p in polygonize(lines) if free.contains(p.representative_point())]
    else:
        polys=list(free.geoms) if hasattr(free,'geoms') else [free]
    return interior,ws,polys

def report(design):
    interior,ws,polys=build(design)
    res={}
    used=set()
    unit_area={}
    for lab in design['labels']:
        pt=Point(lab['at'])
        hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        if not hit: print('LABEL MISS',lab); continue
        i=hit[0]
        if i in used: print('DOUBLE LABEL',lab)
        used.add(i)
        a=polys[i].area
        print(f"{lab['type']:10s} u={lab.get('unit')}  area={a:6.2f}  bbox={[round(x,2) for x in polys[i].bounds]}")
        if lab['type']!='balcony':
            unit_area[lab.get('unit')]=unit_area.get(lab.get('unit'),0)+a
    for i,p in enumerate(polys):
        if i not in used and p.area>0.05: print('UNLABELED', round(p.area,2), [round(x,2) for x in p.bounds])
    print(unit_area)
    # doors
    for dd in design['doors']:
        pt=Point(dd['at'])
        inw=[k for k,w in enumerate(ws) if w is not None and w.buffer(0.01).contains(pt)]
        if not inw:
            fb=OUT.difference(interior)
            if fb.buffer(0.01).contains(pt): continue
            print('DOOR NOT IN WALL',dd)
    return polys

def png(design, fn='plan.png', s=25):
    interior,ws,polys=build(design)
    minx,miny,maxx,maxy=OUT.bounds
    W=int((maxx-minx)*s)+20; H=int((maxy-miny)*s)+20
    xs=(np.arange(W)-10)/s+minx; ys=(np.arange(H)[::-1]-10)/s+miny
    X,Y=np.meshgrid(xs,ys)
    img=np.full((H,W,3),255,np.uint8)
    cols={'living':(255,220,150),'kitchen':(255,170,120),'bedroom':(150,200,255),'bathroom':(150,255,230),'corridor':(220,220,220),'storeroom':(200,180,255),'dining':(255,200,200),'balcony':(200,255,150)}
    ucol={0:(1,1,1),1:(0.85,0.85,0.85),2:(0.95,1,0.9),3:(0.8,0.9,1)}
    for lab in design['labels']:
        pt=Point(lab['at'])
        for p in polys:
            if p.contains(pt):
                m=shapely.contains_xy(p,X,Y)
                c=np.array(cols[lab['type']])*np.array(ucol.get(lab.get('unit'),(0.7,0.7,0.7)))
                img[m]=c.astype(np.uint8)
    for w in ws:
        if w is None: continue
        img[shapely.contains_xy(w,X,Y)]=(60,60,60)
    img[shapely.contains_xy(OUT.difference(interior),X,Y)]=(0,0,0)
    for t,c in CORES:
        img[shapely.contains_xy(c,X,Y)]=(255,0,0) if t=='staircase' else (200,0,200)
    for dd in design['doors']:
        x,y=dd['at']; r=dd['width']/2
        m=(abs(X-x)<0.12)&(abs(Y-y)<0.12)
        img[m]=(0,160,0)
        m=((X-x)**2+(Y-y)**2<r*r)&(((X-x)**2+(Y-y)**2)>(r-0.06)**2)
        img[m]=(0,160,0)
    # grid every 1m
    for gx in range(0,int(maxx)+1):
        i=int((gx-minx)*s)+10; img[::4,i]=(180,180,180)
    for gy in range(0,int(maxy)+1):
        j=H-1-(int((gy-miny)*s)+10); img[j,::4]=(180,180,180)
    raw=b''.join(b'\x00'+img[r].tobytes() for r in range(H))
    def chunk(t,dat): return struct.pack('>I',len(dat))+t+dat+struct.pack('>I',zlib.crc32(t+dat)&0xffffffff)
    with open(fn,'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))

def export(design, fn='layout.json'):
    def g(p): x,y=G(p); return [round(x,2),round(y,2)]
    out={'facade':design['facade'],
         'walls':[{'path':[g(p) for p in w['path']],'thickness':w['thickness']} for w in design['walls']],
         'labels':[dict(l, at=g(l['at'])) for l in design['labels']],
         'doors':[dict(dd, at=g(dd['at'])) for dd in design['doors']]}
    json.dump(out,open(fn,'w'))
    return out

def doorcheck(design):
    interior,ws,polys=build(design)
    labs=[]
    for lab in design['labels']:
        pt=Point(lab['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        labs.append(hit[0] if hit else None)
    def space_at(pt):
        for k,i in enumerate(labs):
            if i is not None and polys[i].buffer(0.02).contains(pt): return design['labels'][k]
        return None
    for dd in design['doors']:
        pt=Point(dd['at'])
        # find wall containing
        best=None
        for k,wl in enumerate(design['walls']):
            if wl['thickness']<=0: continue
            ls=LineString(wl['path'])
            if ls.distance(pt)<wl['thickness']/2+0.01: best=(k,wl,ls)
        if best is None: print('door no wall',dd); continue
        k,wl,ls=best
        # direction of segment
        dpos=ls.project(pt); p1=ls.interpolate(max(dpos-0.01,0)); p2=ls.interpolate(min(dpos+0.01,ls.length))
        dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy); dx/=n; dy/=n
        h=wl['thickness']/2+0.08
        a=space_at(Point(pt.x-dy*h,pt.y+dx*h)); b=space_at(Point(pt.x+dy*h,pt.y-dx*h))
        r=dd['width']/2
        seg=LineString([(pt.x-dx*r,pt.y-dy*r),(pt.x+dx*r,pt.y+dy*r)])
        clash=[j for j,w2 in enumerate(ws) if w2 is not None and j!=k and w2.intersects(seg.parallel_offset(wl['thickness']/2+0.03,'left')) ]
        clash+= [j for j,w2 in enumerate(ws) if w2 is not None and j!=k and w2.intersects(seg.parallel_offset(wl['thickness']/2+0.03,'right'))]
        f=lambda s: None if s is None else (s['type'],s.get('unit'))
        print(dd['kind'],dd['at'],f(a),'<->',f(b),'CLASH' if clash else '')
