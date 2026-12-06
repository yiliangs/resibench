import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
core_u = unary_union(cores)
FAC = 0.3
inner = outline.buffer(-FAC, join_style=2)
THW = math.radians(18.92); THE = math.radians(28.10)
OW = (0.0, 7.78); OE = (18.46, 14.81)
def G(uv,O,th):
    u,v=uv; return (O[0]+u*math.cos(th)+v*math.sin(th), O[1]+u*math.sin(th)-v*math.cos(th))
def W(uv): return G(uv,OW,THW)
def E(uv): return G(uv,OE,THE)
def vofW(p): dx,dy=p[0]-OW[0],p[1]-OW[1]; return dx*math.sin(THW)-dy*math.cos(THW)
def vofE(p): dx,dy=p[0]-OE[0],p[1]-OE[1]; return dx*math.sin(THE)-dy*math.cos(THE)
walls=[]; seeds=[]; doors=[]
def seg(a,b,t): walls.append(([a,b],t))
def wline(u,v0,v1,t): seg(W((u,v0)),W((u,v1)),t)
def hline(v,u0,u1,t): seg(W((u0,v)),W((u1,v)),t)
def eline(u,v0,v1,t): seg(E((u,v0)),E((u,v1)),t)
def ehline(v,u0,u1,t): seg(E((u0,v)),E((u1,v)),t)
def seed(uv,typ,unit,frame='W'): seeds.append((W(uv) if frame=='W' else E(uv),typ,unit))
def wdoor(uv,w,kind,frame='W'): doors.append((W(uv) if frame=='W' else E(uv),w,kind))
def on_at_v(a,b,vf,target):
    t=(vf(a)-target)/(vf(a)-vf(b)); return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def local(p,O,th):
    dx,dy=p[0]-O[0],p[1]-O[1]; return (dx*math.cos(th)+dy*math.sin(th), dx*math.sin(th)-dy*math.cos(th))
def pocket(core_idx, frame, m=0.06, t=0.18):
    poly=cores[core_idx]; O,th=(OW,THW) if frame=='W' else (OE,THE)
    ls=[local(q,O,th) for q in poly.exterior.coords[:-1]]
    u0=min(p[0] for p in ls); u1=max(p[0] for p in ls)
    v0=min(p[1] for p in ls); v1=max(p[1] for p in ls)
    vf=wline if frame=='W' else eline; hf=hline if frame=='W' else ehline
    vf(u0-m, v0-0.7, v1+m, t)
    vf(u1+m, v0-0.7, v1+m, t)
    hf(v1+m, u0-m, u1+m, t)

def stair_wall(a,b,t,sign):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
    if nx*sign<0: nx,ny=-nx,-ny
    ex,ey=dx/L,dy/L
    seg((a[0]-ex*1.3+nx*t/2,a[1]-ey*1.3+ny*t/2),(b[0]+ex*1.3+nx*t/2,b[1]+ey*1.3+ny*t/2),t)
    return (a[0]+nx*t/2,a[1]+ny*t/2),(b[0]+nx*t/2,b[1]+ny*t/2),(nx,ny),(ex,ey)
TW=0.45
wa,wb,nw,ew = stair_wall((15.01,12.99),(18.47,5.21),TW,-1)
ea,eb,ne,ee = stair_wall((17.45,13.83),(20.93,6.05),TW,+1)
# stair short-edge gap chases (top & bottom), offset outward to facade
def edge_chase(a,b,t,ny_sign,ext=1.0):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
    if ny*ny_sign<0: nx,ny=-nx,-ny
    ex,ey=dx/L,dy/L
    seg((a[0]-ex*ext+nx*t/2,a[1]-ey*ext+ny*t/2),(b[0]+ex*ext+nx*t/2,b[1]+ey*ext+ny*t/2),t)
edge_chase((15.01,12.99),(17.45,13.83),0.30,+1)  # top edge -> up
edge_chase((18.47,5.21),(20.93,6.05),0.30,-1)   # bottom edge -> down

# ===== WEST =====
clear_v=2.1; shift=TW+clear_v+0.15
def shifted(a,b,nx,ny,d,ext,ex,ey):
    return (a[0]+nx*d-ex*ext,a[1]+ny*d-ey*ext),(b[0]+nx*d+ex*ext,b[1]+ny*d+ey*ext)
vwa,vwb=shifted((15.01,12.99),(18.47,5.21),nw[0],nw[1],shift,1.3,ew[0],ew[1])
seg(vwa,vwb,0.3)
vT=4.15; vB=5.45; uLiv=10.2; WT=0.25
hline(vT,-1.0,uLiv,WT); hline(vB,-1.0,uLiv,WT)
wline(uLiv,-1.0,vT,WT); wline(uLiv,vB,10.0,WT)
seg(W((uLiv,vT)),W((uLiv,vB)),0.0)   # open living-hall
wline(5.2,-1.0,vT,WT)
wline(3.7,vB,10.0,WT); wline(6.3,vB,10.0,WT); wline(8.0,vB,10.0,WT)
hline(1.905,10.2,14.3,0.4)  # shaft8 absorb full-width (living/storeroom divider)
pocket(0,'W')   # shaft0 near west top facade
pocket(4,'W')   # shaft4 near stair NW top
seed((2.6,2.2),'bedroom',0); seed((7.7,2.2),'bedroom',0)
seed((12.2,6.0),'living',0); seed((5.0,4.8),'corridor',0)
seed((1.9,7.0),'kitchen',0); seed((5.0,7.0),'bathroom',0)
seed((7.1,7.0),'storeroom',0); seed((9.1,7.0),'bathroom',0)
seed((12.2,1.0),'storeroom',0)
seed((15.3,4.4),'corridor',None)
wdoor((2.6,vT),0.85,'room'); wdoor((7.7,vT),0.85,'room')
wdoor((1.9,vB),0.85,'room'); wdoor((5.0,vB),0.85,'room')
wdoor((7.1,vB),0.85,'room'); wdoor((9.1,vB),0.85,'room')
wdoor((11.0,1.905),0.85,'room')  # storeroom (north strip), clear of shaft8 core
doors.append((on_at_v(vwa,vwb,vofW,4.8),1.0,'entrance'))
doors.append((on_at_v(wa,wb,vofW,4.8),1.4,'room'))

# ===== EAST =====
vTe=4.3; vBe=5.6; uLivE=12.5; uW=-1.6; ET=0.38
ehline(vTe,uW,uLivE,ET); ehline(vBe,uW,uLivE,ET)
eline(uLivE,vBe,10.5,ET)
seg(E((uLivE,vTe)),E((uLivE,vBe)),0.0)  # open living-hall
eline(3.0,-1.0,vTe,ET); eline(7.0,-1.0,vTe,ET)
eline(2.6,vBe,10.5,ET); eline(5.0,vBe,10.5,ET); eline(8.6,vBe,10.5,ET); eline(10.4,vBe,10.5,ET)
ehline(2.228,1.0,4.0,0.4)  # shaft7 absorb (grid-aligned duct wall)
pocket(1,'E')   # shaft near stair NE top
pocket(2,'E')   # shaft near east top facade
seed((1.0,1.2),'bedroom',1,'E'); seed((5.0,2.3),'bedroom',1,'E')
seed((5.0,4.95),'corridor',1,'E')
seed((0.8,7.3),'kitchen',1,'E'); seed((3.8,7.3),'bathroom',1,'E')
seed((6.8,7.3),'bedroom',1,'E'); seed((9.5,7.3),'bathroom',1,'E')
seed((11.4,7.3),'storeroom',1,'E'); seed((14.0,4.7),'living',1,'E')
wdoor((1.0,vTe),0.85,'room','E'); wdoor((5.0,vTe),0.85,'room','E')
wdoor((9.5,vTe),0.85,'room','E')  # living-top from hall
wdoor((0.8,vBe),0.85,'room','E'); wdoor((3.8,vBe),0.85,'room','E')
wdoor((6.8,vBe),0.85,'room','E'); wdoor((9.5,vBe),0.85,'room','E')
wdoor((11.2,vBe),0.85,'room','E')
doors.append((on_at_v(ea,eb,vofE,4.95),1.0,'entrance'))

# simulate
bands=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in walls if t>0]
wall_u=unary_union(bands)
sep=[LineString(p).buffer(0.004,cap_style=2,join_style=2) for p,t in walls if t==0]
sep_u=unary_union(sep) if sep else Polygon()
spaces=inner.difference(wall_u).difference(core_u).difference(sep_u)
polys=list(spaces.geoms) if isinstance(spaces,MultiPolygon) else [spaces]
unit_net={0:0.0,1:0.0}; pub=0.0; problems=[]; room_areas={}; unused=0.0
for p in sorted(polys,key=lambda q:-q.area):
    lab=[s for s in seeds if p.contains(Point(s[0]))]
    if len(lab)==1:
        name,unit=lab[0][1],lab[0][2]
        if unit is None: pub+=p.area
        elif name!='balcony': unit_net[unit]+=p.area
        room_areas.setdefault(unit,[]).append((name,round(p.area,2)))
        tag='%s u%s'%(name,unit)
    else:
        tag='PROBLEM(%d)'%len(lab); problems.append((round(p.area,2),[l[1] for l in lab],(round(p.centroid.x,2),round(p.centroid.y,2))))
        if len(lab)==0: unused+=p.area
    print('  %7.2f  %s'%(p.area,tag))
# facade band is always covered by the facade; unused = unlabeled spaces inside inner
print('UNUSED (unlabeled) %.2f -> coverage %.2f%%'%(unused,100*(outline.area-unused)/outline.area))
print('unit0 %.2f (86.4-105.6)  unit1 %.2f (108-132)  public %.2f (<=29.25)'%(unit_net[0],unit_net[1],pub))
print('problems',problems)
print('U0',sorted(room_areas.get(0,[])))
print('U1',sorted(room_areas.get(1,[])))
json.dump({'walls':walls,'seeds':seeds,'doors':doors},open('/home/agent/work/draft.json','w'))

# ---- emit layout.json ----
def r2(p): return [round(p[0],2),round(p[1],2)]
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for p,t in walls:
    out['walls'].append({'path':[r2(q) for q in p],'thickness':round(t,2)})
for at,typ,unit in seeds:
    lab={'at':r2(at),'type':typ}
    if unit is not None: lab['unit']=unit
    out['labels'].append(lab)
for at,w,kind in doors:
    out['doors'].append({'at':r2(at),'width':round(w,2),'kind':kind})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json: %d walls %d labels %d doors'%(len(out['walls']),len(out['labels']),len(out['doors'])))
