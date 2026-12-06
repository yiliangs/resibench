import json, math
import geom as g
from shapely.geometry import Polygon, LineString, Point, MultiLineString, GeometryCollection
from shapely.ops import unary_union, polygonize

def xy(p): return g.to_xy(p)
O = g.O
inner = O.buffer(-0.30)
cores = g.CU
core_solid = unary_union(cores)

cells = []
def cell(u0,v0,u1,v1,unit,typ,group=None):
    cells.append(dict(rect=(u0,v0,u1,v1),unit=unit,typ=typ,group=group,
                      poly=Polygon([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])))

# ---------------- UNIT 0 (2.5) ----------------
cell(-1.47,18.20, 8.50,19.60, 0,'corridor')
cell( 8.50,18.20,10.07,19.60, 0,'storeroom')
cell(-1.47,19.60, 3.16,22.00, 0,'corridor')
cell( 1.20,22.00, 3.16,22.80, 0,'corridor')
cell(-1.47,22.00, 1.20,25.47, 0,'kitchen')
cell( 1.20,22.80, 3.16,25.47, 0,'bathroom')
cell( 3.16,19.60, 6.00,24.48, 0,'bedroom')
cell( 6.00,19.60,10.07,24.48, 0,'living')
# ---------------- UNIT 1 (3.5) ----------------
cell(-1.47,10.36, 2.00,17.00, 1,'bedroom')
cell( 2.00,10.36, 6.00,17.00, 1,'living')
cell( 6.00,11.50, 9.67,14.00, 1,'kitchen')
cell( 6.00,14.00, 9.67,17.00, 1,'corridor')
cell( 9.67,13.50,11.80,14.50, 1,'corridor')
cell( 9.67,14.50,11.80,17.00, 1,'bathroom')
cell( 9.67, 9.21,15.80,13.50, 1,'bedroom')
cell(11.80,13.50,15.80,17.00, 1,'corridor')
# ---------------- public corridor W ----------------
cell(-1.47,17.00,15.80,18.20, None,'corridor')
cell(10.07,18.20,12.21,18.69, None,'corridor')
# ---------------- UNIT 2 (4.5) ----------------
cell(15.80, 7.72,18.50,13.00, 2,'bedroom')
cell(18.50, 7.72,21.00,13.00, 2,'bedroom')
cell(21.00, 7.60,25.50,13.00, 2,'bedroom')
cell(15.80,13.00,17.80,18.79, 2,'corridor')
cell(17.80,13.00,19.80,16.00, 2,'bathroom')
cell(19.80,13.00,21.50,16.00, 2,'bathroom')
cell(21.50,13.00,25.50,16.00, 2,'kitchen')
cell(17.80,16.00,25.50,18.79, 2,'corridor')
cell(14.55,18.79,21.09,22.33, 2,'living')
cell(14.55,18.20,15.80,18.79, 2,'corridor')
cell(21.09,18.79,24.95,20.64, 2,'dining')
cell(24.95,18.18,25.50,18.79, 2,'dining')
# ---------------- UNIT 3 (4.5) ----------------
cell(25.50,11.30,39.50,12.00, 3,'corridor')
cell(25.50, 6.49,28.50,11.30, 3,'bedroom')
cell(28.50, 7.31,31.60,11.30, 3,'bedroom')
cell(31.60, 5.47,39.50,11.30, 3,'bedroom')
cell(25.50,15.00,28.50,18.18, 3,'kitchen')
cell(28.50,12.00,31.20,18.18, 3,'living')
cell(25.50,12.00,28.50,15.00, 3,'bathroom')
cell(31.60,12.00,33.40,13.99, 3,'bathroom')
cell(33.40,12.00,38.00,16.55, 3,'dining')
# ---------------- UNIT 4 (3.5) ----------------
cell(39.50, 4.18,44.00,12.00, 4,'bedroom')
cell(44.00, 5.26,45.50,16.55, 4,'corridor')
cell(45.50, 5.26,46.98,12.00, None,'corridor')
cell(45.50,12.00,46.98,16.55, 4,'corridor')
cell(46.98,10.18,48.59,13.96, None,'corridor')
cell(45.84,13.96,46.98,18.08, 4,'corridor')
cell(38.00,12.00,40.00,14.56, 4,'bathroom')
cell(40.00,12.00,42.00,14.56, 4,'kitchen')
cell(42.00,12.00,44.00,14.56, 4,'corridor')
cell(38.00,14.56,44.00,16.55, 4,'corridor')
cell(39.00,16.55,44.41,20.39, 4,'living')
cell(44.41,16.55,45.84,20.39, 4,'dining')
cell(46.98,13.96,50.15,18.08, 4,'bedroom')
# diagnostic: gaps in tiling
cellunion = unary_union([c['poly'] for c in cells])
gap = inner.difference(core_solid).difference(cellunion)
print('GAP area %.2f'%gap.area)
for gg in (gap.geoms if hasattr(gap,'geoms') else [gap]):
    if gg.area>0.05:
        print('  gap %.2f bounds %s'%(gg.area, tuple(round(v,2) for v in gg.bounds)))

# ---- walls: ring every cell edge ----
def overlap(a0,a1,b0,b1):
    lo,hi=max(a0,b0),min(a1,b1)
    return (lo,hi) if hi-lo>1e-6 else None
wmap={}; wpts={}
def emit(a,b,t):
    ln=LineString([a,b]).intersection(inner)
    for gg in (ln.geoms if hasattr(ln,'geoms') else [ln]):
        if gg.geom_type!='LineString' or gg.length<0.05: continue
        p,q=gg.coords[0],gg.coords[-1]
        k=tuple(sorted([(round(p[0],3),round(p[1],3)),(round(q[0],3),round(q[1],3))]))
        if t>wmap.get(k,-1): wmap[k]=t; wpts[k]=(p,q)
def other_cell(c,mx,my):
    p=Point(mx,my)
    for d in cells:
        if d is c: continue
        if d['poly'].contains(p): return d
    return None
for c in cells:
    u0,v0,u1,v1=c['rect']
    for a,b,dx,dy in [((u0,v0),(u1,v0),0,-1),((u1,v0),(u1,v1),1,0),((u1,v1),(u0,v1),0,1),((u0,v1),(u0,v0),-1,0)]:
        mx,my=(a[0]+b[0])/2+dx*0.06,(a[1]+b[1])/2+dy*0.06
        nb=other_cell(c,mx,my)
        if nb is None:
            t=0.20
        elif nb['unit']==c['unit']:
            if c['group'] is not None and c['group']==nb['group']: continue
            t=0.10
        else:
            t=0.20
        emit(a,b,t)
wall_segs=[(wpts[k][0],wpts[k][1],t) for k,t in wmap.items()]

# core rings
for c in cores:
    ring=c.buffer(0.10).exterior.coords[:]
    for k in range(len(ring)-1):
        wall_segs.append((ring[k],ring[k+1],0.20))

# wall band physically separates spaces
band=unary_union([LineString([p0,p1]).buffer(t/2,cap_style=1,join_style=1) for p0,p1,t in wall_segs if t>0])
free=inner.difference(band).difference(core_solid)
faces=[f for f in (free.geoms if hasattr(free,'geoms') else [free]) if f.area>0.2]

def assign(f):
    pt=f.representative_point(); best=None;ba=0
    for c in cells:
        a=f.intersection(c['poly']).area
        if a>ba: ba=a;best=c
    return best

from collections import defaultdict
ua=defaultdict(float); pub=0
print('SPACES:')
rows=[]
for f in faces:
    c=assign(f)
    clear=f.difference(band).area
    u,t=(c['unit'],c['typ']) if c else (None,'?')
    rows.append((u,t,clear,f))
    if u is None: pub+=clear
    elif t!='balcony': ua[u]+=clear
for u,t,clear,f in sorted(rows,key=lambda r:(str(r[0]),r[1])):
    print('  unit=%s %-10s %6.2f at=(%.2f,%.2f)'%(u,t,clear,*f.representative_point().coords[0]))
print('NET:',{k:round(v,1) for k,v in sorted(ua.items())},'targets',[p['net_area'] for p in g.DATA['programme']])
print('public corridor',round(pub,2))
cov=unary_union([f for f in faces]+[band,core_solid,O.difference(inner)])
print('coverage %.3f'%(cov.intersection(O).area/O.area))

# ---------------- EMIT JSON ----------------
def r2(p):
    x,y=xy(p); return [round(x,2),round(y,2)]
out_walls=[]
seen=set()
for p0,p1,t in wall_segs:
    if t<=0: continue
    a,b=r2(p0),r2(p1)
    if a==b: continue
    key=(tuple(a),tuple(b),t)
    if key in seen: continue
    seen.add(key)
    out_walls.append({"path":[a,b],"thickness":round(t,2)})
labels=[]
for f in faces:
    c=assign(f)
    if f.difference(band).area<0.3: continue
    u,t=(c['unit'],c['typ']) if c else (None,'corridor')
    if t=='bathroom' and f.difference(band).area<1.0: t='corridor'
    pt=f.representative_point().coords[0]
    lab={"at":r2(pt),"type":t}
    if u is not None: lab["unit"]=u
    labels.append(lab)
# doors
doors=[]
ent=[(1.0,18.20,0),(14.0,17.0,1),(15.80,17.6,2),(37.0,16.45,3),(39.10,17.5,4)]
for u,v,un in ent:
    doors.append({"at":r2((u,v)),"width":1.0,"kind":"entrance"})
doors.append({"at":r2((11.0,18.69)),"width":1.2,"kind":"room"})
# room doors at same-unit shared edges (t=0.12)
for i in range(len(cells)):
    for j in range(i+1,len(cells)):
        a,b=cells[i]['rect'],cells[j]['rect']
        if cells[i]['unit']!=cells[j]['unit'] or cells[i]['unit'] is None: continue
        if cells[i]['group'] is not None and cells[i]['group']==cells[j]['group']: continue
        ti,tj=cells[i]['typ'],cells[j]['typ']
        pair={ti,tj}
        if ('bedroom' in pair and 'kitchen' in pair) or pair=={'bedroom'}: continue
        if 'bathroom' in pair and 'kitchen' in pair: continue
        mid=None
        if abs(a[2]-b[0])<1e-6 or abs(b[2]-a[0])<1e-6:
            u=a[2] if abs(a[2]-b[0])<1e-6 else a[0]
            ov=overlap(a[1],a[3],b[1],b[3])
            if ov and ov[1]-ov[0]>0.9: mid=(u,(ov[0]+ov[1])/2)
        if abs(a[3]-b[1])<1e-6 or abs(b[3]-a[1])<1e-6:
            v=a[3] if abs(a[3]-b[1])<1e-6 else a[1]
            ov=overlap(a[0],a[2],b[0],b[2])
            if ov and ov[1]-ov[0]>0.9: mid=((ov[0]+ov[1])/2,v)
        if mid: doors.append({"at":r2(mid),"width":0.85,"kind":"room"})
json.dump({"facade":0.3,"walls":out_walls,"labels":labels,"doors":doors}, open('layout.json','w'))
print('WROTE layout.json walls=%d labels=%d doors=%d'%(len(out_walls),len(labels),len(doors)))
