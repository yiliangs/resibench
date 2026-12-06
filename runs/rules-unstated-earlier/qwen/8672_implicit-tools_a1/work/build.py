import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import transform as shtransform, unary_union

data = json.load(open('/home/agent/work/input.json'))
a = math.atan(0.174); ca, sa = math.cos(a), math.sin(a)
V0=10.2; U0=1.8
def fwd(x,y): return (ca*x-sa*y+U0, sa*x+ca*y-V0)
def inv(u,v):
    u-=U0; v+=V0
    return (ca*u+sa*v, -sa*u+ca*v)
outline = shtransform(lambda x,y: fwd(x,y), Polygon(data['outline']))
FAC=0.3
interior = outline.buffer(-FAC)
cores=[]
for c in data['cores']:
    p=c['polygon']; poly=Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append(shtransform(lambda x,y: fwd(x,y), poly))
coreU=unary_union(cores)

DW=0.2; PW=0.1
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(u,v,t,unit=None): labels.append((u,v,t,unit))
def D(u,v,w,kind): doors.append((u,v,w,kind))

# ---- boundary / core walls ----
cs=[(4.8,7.75),(9.61,7.75),(9.61,7.66),(11.03,7.66),(11.03,7.75),(11.24,7.75),
    (11.24,7.745),(13.79,7.745),(13.79,7.75),(27.67,7.75),(27.67,7.72),(30.22,7.72),
    (30.22,7.75),(30.46,7.75),(30.46,7.607),(31.87,7.607),(31.87,7.75),(45.74,7.75),
    (45.74,7.659),(48.32,7.659),(48.32,7.75),(48.56,7.75),(48.56,7.536),(49.97,7.536),
    (49.97,7.75),(50.0,7.75)]
W(cs,DW)
W([(4.8,0.15),(4.8,12.3)],DW)
W([(9.61,4.49),(9.61,7.75)],DW)
W([(13.79,0.15),(13.79,7.75)],DW)
W([(27.67,0.15),(27.67,7.75)],DW)
W([(31.87,4.49),(31.87,7.75)],DW)
W([(38.8,0.15),(38.8,7.75)],DW)
W([(45.74,0.15),(45.74,7.75)],DW)
W([(49.97,4.49),(49.97,10.4)],DW)
W([(9.61,4.55),(13.79,4.55)],DW)
W([(27.67,4.55),(31.87,4.55)],DW)
W([(45.74,4.49),(49.97,4.49)],DW)
W([(49.97,10.0),(59.4,10.0)],DW)
L(20.0,8.5,'corridor')
D(12.5,7.745,1.2,'room'); D(28.9,7.72,1.2,'room'); D(47.0,7.659,1.2,'room')
D(10.3,7.66,1.0,'room'); D(31.2,7.607,1.0,'room'); D(49.3,7.536,1.0,'room')

# ================= UNIT 1 (1.5) u[0,5] full depth =================
W([(0.0,6.0),(2.6,6.0)],PW)
W([(2.6,6.0),(2.6,8.2)],PW)
W([(2.6,6.0),(4.8,6.0)],0.0)
W([(0.0,8.2),(4.8,8.2)],PW)
W([(0.0,10.2),(4.8,10.2)],PW)
L(2.4,3.0,'living',1); L(1.4,7.1,'bathroom',1); L(3.6,7.1,'kitchen',1)
L(2.4,9.2,'corridor',1); L(2.4,11.2,'storeroom',1)
D(4.8,9.2,1.0,'entrance'); D(1.5,8.2,0.8,'room'); D(3.6,8.2,0.8,'room'); D(2.4,10.2,0.8,'room')

# ================= UNIT 4 (1.5) u[5,9.61]v[0,7.75] + S1 =================
W([(4.8,4.0),(9.61,4.0)],PW)
W([(9.61,4.0),(9.61,4.55)],PW)
W([(6.8,4.0),(6.8,7.75)],PW)
W([(8.0,4.0),(8.0,7.75)],PW)
L(10.0,2.2,'living',4); L(5.9,5.8,'bathroom',4); L(7.4,5.8,'corridor',4); L(8.8,5.8,'kitchen',4)
D(7.4,7.75,1.0,'entrance'); D(7.4,4.0,0.8,'room'); D(5.9,4.0,0.8,'room'); D(8.8,4.0,0.8,'room')

# ================= UNIT 2 (3.5) zone B u[13.79,27.67]v[0,7.75] =================
W([(18.0,4.5),(27.67,4.5)],PW)
W([(13.79,4.5),(18.0,4.5)],0.0)
W([(20.0,0.0),(20.0,4.5)],PW)
W([(23.8,0.0),(23.8,4.5)],PW)
W([(18.0,4.5),(18.0,7.75)],PW)
W([(20.0,5.5),(20.0,7.75)],PW)
W([(18.0,5.5),(20.0,5.5)],PW)
L(17.0,2.2,'living',2); L(21.9,2.2,'bedroom',2); L(25.6,2.2,'bedroom',2)
L(16.0,6.0,'kitchen',2); L(19.0,6.6,'bathroom',2); L(24.0,6.0,'corridor',2)
D(24.0,7.75,1.0,'entrance'); D(21.9,4.5,0.8,'room'); D(25.6,4.5,0.8,'room')
D(18.0,6.0,0.8,'room'); D(19.0,5.5,0.8,'room')

# ================= UNIT 0 (2.5) zone C west u[31.87,38.8]v[0,7.75] + S2 =================
W([(31.87,3.5),(36.8,3.5)],PW)
W([(36.8,3.5),(38.8,3.5)],0.0)
W([(33.8,3.5),(33.8,7.75)],PW)
W([(31.87,3.5),(31.87,4.55)],PW)
W([(36.8,3.5),(36.8,7.75)],PW)
L(35.0,1.8,'living',0); L(32.9,5.6,'bathroom',0); L(35.3,5.6,'bedroom',0); L(37.8,5.6,'kitchen',0)
D(37.8,7.75,1.0,'entrance'); D(35.3,3.5,0.8,'room'); D(32.9,3.5,0.8,'room')

# ================= UNIT 3 (1.5) zone C east u[38.8,45.74]v[0,7.75] =================
W([(38.8,4.0),(45.74,4.0)],PW)
W([(41.0,4.0),(41.0,7.75)],PW)
W([(42.2,4.0),(42.2,7.75)],PW)
L(42.2,2.0,'living',3); L(39.9,5.8,'bathroom',3); L(41.6,5.8,'corridor',3); L(43.9,5.8,'kitchen',3)
D(41.6,7.75,1.0,'entrance'); D(41.6,4.0,0.8,'room'); D(39.9,4.0,0.8,'room'); D(43.9,4.0,0.8,'room')

# ================= UNIT 5 (3.5) east block u[49.97,59.4]v[0,10] + S3(open living) =================
W([(49.97,5.0),(55.0,5.0)],PW)
W([(55.0,0.0),(55.0,10.0)],PW)
W([(55.0,4.0),(59.4,4.0)],PW)
W([(55.0,7.5),(59.4,7.5)],PW)
W([(53.0,5.0),(53.0,10.0)],PW)
W([(53.0,7.5),(55.0,7.5)],PW)
L(52.5,2.5,'living',5); L(57.1,2.0,'bedroom',5); L(57.1,5.7,'bedroom',5); L(57.1,8.7,'storeroom',5)
L(51.5,7.4,'kitchen',5); L(54.0,6.2,'corridor',5); L(54.0,8.7,'bathroom',5)
D(49.97,8.4,1.0,'entrance'); D(52.5,5.0,0.8,'room'); D(53.0,6.2,0.8,'room')
D(55.0,2.0,0.8,'room'); D(55.0,5.7,0.8,'room'); D(54.0,7.5,0.8,'room'); D(57.1,7.5,0.8,'room')

# extend south wall ends below outline so they fully meet the facade band (no gaps)
walls=[([(u,(-0.5 if v<=0.2 else v)) for u,v in path],t) for path,t in walls]

# ================= CHECKER =================
def wall_region(openings=False):
    regs=[]
    for path,t in walls:
        if openings and t==0: continue
        tt = t if t>0 else 0.002
        regs.append(LineString(path).buffer(tt/2, cap_style=2, join_style=2))
    wr=unary_union(regs)
    if openings:
        ops=[]
        for (u,v,w,kind) in doors:
            best=None; bd=1e9
            for path,t in walls:
                ls=LineString(path); d=ls.distance(Point(u,v))
                if d<bd: bd=d; best=(path,t)
            path,t=best; ls=LineString(path)
            s=ls.project(Point(u,v)); eps=0.05
            p1=ls.interpolate(max(0,s-eps)); p2=ls.interpolate(min(ls.length,s+eps))
            dx=p2.x-p1.x; dy=p2.y-p1.y; n=math.hypot(dx,dy); dx/=n; dy/=n
            tt=(t if t>0 else 0.002)+0.06; nx=-dy; ny=dx; hw=w/2; ht=tt/2
            corners=[(u+dx*hw+nx*ht,v+dy*hw+ny*ht),(u+dx*hw-nx*ht,v+dy*hw-ny*ht),
                     (u-dx*hw-nx*ht,v-dy*hw-ny*ht),(u-dx*hw+nx*ht,v-dy*hw+ny*ht)]
            ops.append(Polygon(corners))
        wr=wr.difference(unary_union(ops))
    return wr

def components(wr):
    avail=interior.difference(coreU).difference(wr)
    polys=list(avail.geoms) if avail.geom_type=='MultiPolygon' else [avail]
    return [p for p in polys if p.area>0.05]

def comp_of(polys,u,v):
    p=Point(u,v)
    for i,q in enumerate(polys):
        if q.covers(p): return i
    return None

solid=components(wall_region(False))
print('=== ROOM AREAS (solid walls) ===')
unit_rooms={}
unlabeled=[]
for i,p in enumerate(solid):
    lab=None
    for (u,v,t,unit) in labels:
        if p.covers(Point(u,v)): lab=(t,unit); break
    if lab is None:
        if p.area>1.0: unlabeled.append((round(p.area,1),[round(c,1) for c in p.centroid.coords[0]]))
        continue
    t,unit=lab
    unit_rooms.setdefault(unit,[]).append((t,round(p.area,2),[round(b,1) for b in p.bounds]))
targets={0:64,1:46,2:97,3:46,4:46,5:97}
for unit in sorted([u for u in unit_rooms if u is not None]):
    rs=unit_rooms[unit]; tot=round(sum(a for _,a,_ in rs),2)
    nroom=sum(1 for t,_,_ in rs if t in ('living','bedroom'))
    kitchen=0.5 if any(t=='kitchen' for t,_,_ in rs) else 0
    dev=round(100*(tot-targets[unit])/targets[unit],1)
    print(f'unit {unit}: net={tot} target={targets[unit]} dev={dev}%  rooms={nroom+kitchen}  {rs}')
print('unlabeled >1m2:', unlabeled)
for (u,v,t,unit) in labels:
    if comp_of(solid,u,v) is None:
        print('LABEL IN WALL/VOID:',t,unit,round(u,2),round(v,2))
# door-on-wall check
wr=wall_region(False)
for (u,v,w,kind) in doors:
    if not wr.buffer(0.02).covers(Point(u,v)):
        print('DOOR NOT ON WALL:',kind,round(u,2),round(v,2))
# connectivity per unit: rooms connected to entrance within unit (ignore corridor)
openpol=components(wall_region(True))
def oc(u,v): return comp_of(openpol,u,v)
print('=== CONNECTIVITY (unit rooms reachable from entrance) ===')
for unit in range(6):
    ent=[(u,v) for (u,v,w,k) in doors if k=='entrance' and comp_of(solid,u,v) is not None]
    # find entrance for this unit: the one whose open comp contains this unit's rooms
    rooms=[(u,v,t) for (u,v,t,un) in labels if un==unit]
    reach=set()
    for (eu,ev) in [(u,v) for (u,v,w,k) in doors if k=='entrance']:
        o=oc(eu,ev)
        if o is None: continue
        if any(oc(ru,rv)==o for (ru,rv,t) in rooms):
            for (ru,rv,t) in rooms:
                if oc(ru,rv)==o: reach.add(t)
    missing=[t for (ru,rv,t) in rooms if t not in reach]
    print(f'unit {unit}: reachable={sorted(reach)} missing={missing}')

# ---- transform & write ----
def r2(p): return [round(p[0],2),round(p[1],2)]
def clip(path):
    g=LineString(path).intersection(outline)
    if g.is_empty: return path
    if g.geom_type=='LineString': return list(g.coords)
    if g.geom_type=='MultiLineString':
        pts=[]
        for ls in g.geoms: pts+=list(ls.coords)
        return pts
    return path
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for path,t in walls:
    out['walls'].append({'path':[r2(inv(u,v)) for u,v in clip(path)],'thickness':t})
for u,v,t,unit in labels:
    d={'at':r2(inv(u,v)),'type':t}
    if unit is not None: d['unit']=unit
    out['labels'].append(d)
for u,v,w,kind in doors:
    out['doors'].append({'at':r2(inv(u,v)),'width':w,'kind':kind})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json', len(out['walls']),'walls',len(out['labels']),'labels',len(out['doors']),'doors')
