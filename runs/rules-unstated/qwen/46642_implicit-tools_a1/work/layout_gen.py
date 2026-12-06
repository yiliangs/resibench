import json
from shapely.geometry import Polygon, box, Point, LineString, MultiLineString
from shapely.ops import unary_union, polygonize, linemerge
from shapely import affinity

DATA=json.load(open('/home/agent/work/input.json'))
OUTLINE=Polygon(DATA['outline'])
CORES=[]
for c in DATA['cores']:
    p=c['polygon']
    CORES.append(Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p))
CORE_U=unary_union(CORES)
FAC=0.3
INTERIOR=OUTLINE.buffer(-FAC, join_style=2)

# corridor
C=unary_union([box(9.88,16.81,16.25,18.31),box(16.25,12.96,17.75,22.16),
               box(17.75,12.96,22.55,14.46),box(22.55,12.96,24.05,20.66),
               box(17.75,20.66,19.87,22.16)])
C=C.intersection(INTERIOR)

free=INTERIOR.difference(CORE_U).difference(C)

masks={
 0: unary_union([box(0,8,9.88,21.64),box(9.88,10.05,16.25,16.81),box(9.88,18.31,16.25,21.64)]),
 3: box(9.88,21.64,22.55,35),
 1: box(16,0,28.9,14.06),
 2: unary_union([box(24.05,14.06,37,26.5),box(22.55,20.66,24.05,26.5)]),
}
UR={u: free.intersection(m) for u,m in masks.items()}

# rooms: (unit, name, type, box)
R=[
 (0,'loggia','balcony',box(0,8,2.3,21.64)),
 (0,'living','living',box(2.3,8,7,13.5)),
 (0,'kitchen','kitchen',box(7,8,9.88,13.5)),
 (0,'bathA','bathroom',box(2.3,13.5,4.0,16.5)),
 (0,'bathB','bathroom',box(4.0,13.5,6.0,16.5)),
 (0,'hallW','corridor',box(6.0,13.5,9.88,16.5)),
 (0,'bedA','bedroom',box(2.3,16.5,6.0,21.64)),
 (0,'bedB','bedroom',box(6.0,16.5,9.88,21.64)),
 (0,'hall','corridor',box(9.88,13.5,16.25,16.81)),
 (0,'store','storeroom',box(9.88,10.05,13,13.5)),
 (0,'bedC','bedroom',box(13,10.05,16.25,13.5)),
 (0,'bedD','bedroom',box(9.88,18.31,16.25,21.64)),
 (3,'loggia','balcony',box(9.88,31.6,22.55,35)),
 (3,'living','living',box(9.88,21.64,14.5,27.0)),
 (3,'kitchen','kitchen',box(14.5,21.64,17.0,27.0)),
 (3,'hall','corridor',box(17.0,21.64,22.55,24.5)),
 (3,'bath','bathroom',box(17.0,24.5,22.55,27.0)),
 (3,'bedA','bedroom',box(9.88,27.0,14.5,31.6)),
 (3,'bedB','bedroom',box(14.5,27.0,22.55,31.6)),
 (1,'loggia','balcony',box(16,0,28.9,3.0)),
 (1,'living','living',box(16,3.0,22,8.0)),
 (1,'kitchen','kitchen',box(22,3.0,25.5,8.0)),
 (1,'bath','bathroom',box(25.5,3.0,28.9,8.0)),
 (1,'bedA','bedroom',box(16,8.0,22,11.0)),
 (1,'bedB','bedroom',box(22,8.0,25.5,11.0)),
 (1,'bedC','bedroom',box(25.5,8.0,28.9,14.06)),
 (1,'hall','corridor',box(16,11.0,25.5,14.06)),
 (2,'loggia','balcony',box(34.5,14.06,37,26.5)),
 (2,'hall','corridor',box(24.05,14.06,26.0,20.0)),
 (2,'living','living',box(26.0,14.06,29.5,20.0)),
 (2,'kitchen','kitchen',box(29.5,14.06,32.0,20.0)),
 (2,'bath','bathroom',box(32.0,14.06,34.5,17.5)),
 (2,'store','storeroom',box(32.0,17.5,34.5,20.0)),
 (2,'bedA','bedroom',box(22.55,20.0,29.5,26.5)),
 (2,'bedB','bedroom',box(29.5,20.0,32.0,26.5)),
 (2,'bedC','bedroom',box(32.0,20.0,34.5,26.5)),
]
cells=[]  # (unit,name,type,poly)
for u,n,t,b in R:
    p=UR[u].intersection(b)
    if p.area>0.5: cells.append((u,n,t,p))
cells.append((None,'pub','corridor',C))

# verify tiling
allp=unary_union([c[3] for c in cells])
print('tiling gap', free.difference(allp).area, 'overlap', allp.area-sum(c[3].area for c in cells))

# derive walls: per-cell boundary edges, clipped off the facade line, thickness by neighbour test
import math
FACLINE=INTERIOR.exterior
def cell_at(pt):
    for i,(u,n,t,p) in enumerate(cells):
        if p.contains(Point(pt)): return i
    return None
def side_info(a,b):
    mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
    dx,dy=b[0]-a[0],b[1]-a[1]
    L=math.hypot(dx,dy)
    if L<1e-9: return None
    nx,ny=-dy/L,dx/L
    i=cell_at((mx+nx*0.05,my+ny*0.05)); j=cell_at((mx-nx*0.05,my-ny*0.05))
    return i,j
walls=[]
for i,(u,n,t,p) in enumerate(cells):
    rings=[p.exterior]+list(p.interiors)
    for r in rings:
        cs=list(r.coords)
        for a,b in zip(cs,cs[1:]):
            seg=LineString([a,b]).difference(FACLINE.buffer(0.002))
            if seg.is_empty: continue
            parts=seg.geoms if seg.geom_type=='MultiLineString' else [seg]
            for g in parts:
                if g.length<0.05: continue
                a2,b2=g.coords[0],g.coords[-1]
                info=side_info(a2,b2)
                if info is None: continue
                ii,jj=info
                if ii is None and jj is None: continue
                if ii==jj: continue
                ui=cells[ii][0] if ii is not None else 'core'
                uj=cells[jj][0] if jj is not None else 'core'
                if ui=='core' or uj=='core' or ui is None or uj is None or ui!=uj:
                    th=0.2
                else:
                    ti=cells[ii][2]; tj=cells[jj][2]
                    th=0.15 if 'balcony' in (ti,tj) else 0.12
                dx,dy=b2[0]-a2[0],b2[1]-a2[1]
                LL=math.hypot(dx,dy); dx,dy=dx/LL,dy/LL
                e=0.15
                pa=(a2[0]-dx*e,a2[1]-dy*e); pb=(b2[0]+dx*e,b2[1]+dy*e)
                walls.append({"path":[[round(pa[0],2),round(pa[1],2)],[round(pb[0],2),round(pb[1],2)]],"thickness":th})

labels=[]
for u,n,t,p in cells:
    rp=p.representative_point()
    d={"at":[round(rp.x,2),round(rp.y,2)],"type":t}
    if u is not None: d["unit"]=u
    labels.append(d)

# doors by cell name pairs
def cellidx(u,n):
    for i,c in enumerate(cells):
        if c[0]==u and c[1]==n: return i
    return None
def shared_mid(i,j):
    pi=cells[i][3]; pj=cells[j][3]
    sh=pi.boundary.intersection(pj.boundary)
    if sh.is_empty: return None
    if sh.geom_type=='LineString': ln=sh
    elif sh.geom_type=='MultiLineString': ln=max(sh.geoms,key=lambda g:g.length)
    else: return None
    m=ln.interpolate(ln.length/2)
    return (m.x,m.y)
doors=[]
def door(u,n1,n2,w=0.9,k="room"):
    i=cellidx(u,n1); j=cellidx(u,n2)
    m=shared_mid(i,j)
    if m is None:
        print('NO SHARED EDGE',u,n1,n2); return
    doors.append({"at":[round(m[0],2),round(m[1],2)],"width":w,"kind":k})
def doorpub(u,n,w=1.0):
    i=cellidx(u,n); j=cellidx(None,'pub')
    m=shared_mid(i,j)
    if m is None: print('NO SHARED EDGE pub',u,n); return
    doors.append({"at":[round(m[0],2),round(m[1],2)],"width":w,"kind":"entrance"})

# unit0
doorpub(0,'hall')
door(0,'hall','hallW'); door(0,'hall','store'); door(0,'hall','bedC')
door(0,'hallW','kitchen'); door(0,'hallW','living'); door(0,'hallW','bathB'); door(0,'hallW','bedB')
door(0,'bathB','bathA'); door(0,'bathA','bedA'); door(0,'bedB','bedA')
door(0,'living','kitchen')
door(0,'bedD','bedB')
# unit3
doorpub(3,'hall')
door(3,'hall','kitchen'); door(3,'hall','bath')
door(3,'kitchen','living'); door(3,'living','bedA'); door(3,'kitchen','bedB')
door(3,'bedB','bath')
# unit1
doorpub(1,'hall')
door(1,'hall','bedA'); door(1,'hall','bedB'); door(1,'hall','bedC')
door(1,'bedA','living'); door(1,'bedB','kitchen'); door(1,'bedC','bath')
door(1,'living','kitchen'); door(1,'kitchen','bath')
# unit2
doorpub(2,'hall')
door(2,'hall','living'); door(2,'living','kitchen'); door(2,'kitchen','bath'); door(2,'kitchen','store')
door(2,'living','bedA'); door(2,'bedA','bedB'); door(2,'bedB','bedC'); door(2,'bedC','store')
# loggia access
door(0,'loggia','living')
door(1,'loggia','living')
door(2,'loggia','bedC')
door(3,'loggia','bedA')
# stair door: corridor|stair core west face
doors.append({"at":[17.75,17.5],"width":1.0,"kind":"room"})

out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
