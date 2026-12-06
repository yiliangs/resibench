import json
from shapely.geometry import box, Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, transform
from geo import OUT, CORE, to_local, to_global, U, V, O
import numpy as np

FAC=0.3
DATA=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ol=Polygon([to_local(p) for p in DATA['outline']])
cl=Polygon([to_local(p) for p in DATA['cores'][0]['polygon']])
interior=ol.buffer(-FAC, join_style=2)
avail=interior.difference(cl)

def B(s0,t0,s1,t1): return box(s0,t0,s1,t1)

# raw spaces (local). type, unit
RAW = {
 'bed1':(B(-1,-1,4.2,5.15),'bedroom',0),
 'bed2':(B(4.2,-1,8.5,3.65),'bedroom',0),
 'bath0':(B(8.5,-1,10.4,3.65),'bathroom',0),
 'stor0':(B(10.4,-1,12.1,3.65),'storeroom',0),
 'bath0b':(unary_union([B(12.1,-1,13.0,3.65),B(11.5,3.65,13.0,5.15)]),'bathroom',0),
 'hall0':(B(4.2,3.65,11.5,5.15),'corridor',0),
 'kitchen0':(B(6.5,5.15,8.55,7.2),'kitchen',0),
 'living0':(B(1.0,5.15,8.55,8.8).difference(B(6.5,5.15,8.55,7.2)),'living',0),
 'bath1':(B(13.0,-1,16,5.15),'bathroom',1),
 'living1':(B(10.0,5.15,16,9.4),'living',1),
 'kitchen1':(B(11.5,9.4,15.0,11.2),'kitchen',1),
 'hall1':(unary_union([B(3.67,11.66,11.5,13.16),B(3.0,11.66,3.67,13.16),B(6.96,11.2,11.5,11.66),B(10,9.4,11.5,11.66)]),'corridor',1),
 'stor2':(B(11.5,11.2,13.5,13.16),'storeroom',1),
 'bedA':(B(-2.5,13.16,3.67,18.5),'bedroom',1),
 'bedB':(B(3.67,13.16,6.2,18.5),'bedroom',1),
 'bedC':(B(6.2,13.16,8.75,18.5),'bedroom',1),
 'bedD':(B(8.75,13.16,11.3,18.5),'bedroom',1),
 'bath3':(B(11.3,13.16,13.4,18.5),'bathroom',1),
 'corr':(unary_union([B(8.55,5.15,10,9.35),B(6.96,9.35,10,10.8)]),'corridor',None),
 'g1':(B(3.67,11.24,6.96,11.66),'gap',None),
 'g2':(B(6.96,10.8,10,11.2),'gap',None),
 'g3':(B(1.77,9.4,3.67,11.66),'gap',None),
 'g7':(B(2.07,11.66,3.0,13.16),'gap',None),
 'pw':(B(2.07,8.8,3.67,9.4),'gap',None),
 'pe':(B(6.96,8.8,8.55,9.4),'gap',None),
 'g5':(B(13.5,11.2,15.26,13.16),'gap',None),
 'g6':(B(13.4,13.16,14.5,18.5),'gap',None),
 'g4':(B(15.0,9.4,15.26,11.2),'gap',None),
}
# open connections (zero thickness): pairs
OPEN={('living0','kitchen0'),('living1','kitchen1'),('hall0','living0'),('living1','hall1')}

spaces={}
for k,(g,typ,u) in RAW.items():
    spaces[k]=(g.intersection(avail),typ,u)

# coverage check
cov=unary_union([s[0] for s in spaces.values()])
print('uncovered', round(avail.difference(cov).area,3))
for p in (avail.difference(cov).geoms if avail.difference(cov).geom_type=='MultiPolygon' else [avail.difference(cov)]):
    if p.area>0.05:
        c=to_local((p.centroid.x,p.centroid.y)); print('  gap',round(p.area,2),(round(c[0],2),round(c[1],2)))

# shared edges -> walls
def edges(g):
    b=g.boundary
    return list(b.geoms) if b.geom_type=='MultiLineString' else [b]

walls=[]
seen=set()
keys=list(spaces)
for i in range(len(keys)):
    for j in range(i+1,len(keys)):
        a,b=keys[i],keys[j]
        ga,ta,ua=spaces[a]; gb,tb,ub=spaces[b]
        inter=ga.boundary.intersection(gb.boundary)
        if inter.is_empty: continue
        segs=list(inter.geoms) if inter.geom_type in ('MultiLineString','GeometryCollection') else [inter]
        for s in segs:
            if s.geom_type!='LineString' or s.length<0.05: continue
            key=tuple(sorted([a,b]))
            if (a,b) in OPEN or (b,a) in OPEN:
                th=0.0
            elif ua!=ub:
                th=0.2
            else:
                th=0.15
            coords=[(round(x,3),round(y,3)) for x,y in s.coords]
            walls.append((coords,th,a,b))
# core walls: space boundary touching core
for k,(g,typ,u) in spaces.items():
    inter=g.boundary.intersection(cl.boundary)
    if inter.is_empty: continue
    segs=list(inter.geoms) if inter.geom_type in ('MultiLineString','GeometryCollection') else [inter]
    for s in segs:
        if s.geom_type!='LineString' or s.length<0.05: continue
        coords=[(round(x,3),round(y,3)) for x,y in s.coords]
        walls.append((coords,0.2,k,'core'))

# merge collinear duplicate walls (same geometry) keep max thickness
merged={}
for coords,th,a,b in walls:
    key=frozenset([a,b])
    gkey=tuple(coords)
    if gkey in merged:
        merged[gkey]=(max(merged[gkey][0],th),a,b)
    else:
        merged[gkey]=(th,a,b)

LABELS=[
 ((2.2,2.5),'bedroom',0),((6.3,1.8),'bedroom',0),((9.4,1.8),'bathroom',0),
 ((11.2,1.8),'storeroom',0),((12.4,4.4),'bathroom',0),((7.0,4.4),'corridor',0),
 ((4.0,7.5),'living',0),((7.6,6.0),'kitchen',0),
 ((14.2,2.5),'bathroom',1),((12.5,7.0),'living',1),((12.5,10.3),'kitchen',1),
 ((7.0,12.5),'corridor',1),((12.4,12.4),'storeroom',1),
 ((0.5,15.5),'bedroom',1),((4.9,15.5),'bedroom',1),((7.5,15.5),'bedroom',1),
 ((10.0,15.5),'bedroom',1),((12.3,15.5),'bathroom',1),
 ((9.35,7.0),'corridor',None),
]
DOORS=[
 ((8.55,8.0),1.0,'entrance'),((10.0,8.0),1.0,'entrance'),
 ((4.2,4.4),0.85,'room'),((6.3,3.65),0.85,'room'),((9.4,3.65),0.85,'room'),
 ((11.2,3.65),0.85,'room'),((11.5,4.4),0.85,'room'),
 ((14.0,5.15),0.85,'room'),
 ((11.5,12.4),0.85,'room'),
 ((3.3,13.16),0.85,'room'),((4.9,13.16),0.85,'room'),((7.5,13.16),0.85,'room'),
 ((10.0,13.16),0.85,'room'),((12.3,13.16),0.85,'room'),
]

def extend(coords):
    import numpy as np
    from shapely.geometry import Point as P
    pts=[np.array(c) for c in coords]
    if len(pts)==2:
        d=pts[1]-pts[0]; L=np.linalg.norm(d)
        if L>1e-6:
            u=d/L
            if P(*pts[0]).distance(interior.boundary)<0.12:
                pts[0]=pts[0]-u*0.35
            if P(*pts[-1]).distance(interior.boundary)<0.12:
                pts[-1]=pts[-1]+u*0.35
    return [tuple(p) for p in pts]

def build():
    walls=[{'path':[to_global(*p) for p in extend(coords)],'thickness':th} for coords,(th,a,b) in merged.items()]
    labels=[]
    for (s,t),typ,u in LABELS:
        d={'at':list(to_global(s,t)),'type':typ}
        if u is not None: d['unit']=u
        labels.append(d)
    doors=[{'at':list(to_global(s,t)),'width':w,'kind':k} for (s,t),w,k in DOORS]
    return {'facade':FAC,'walls':walls,'labels':labels,'doors':doors}

if __name__=='__main__':
    json.dump(build(), open('layout.json','w'), indent=1)
    print('wrote layout.json, nwalls',len(merged))
