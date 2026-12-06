import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize

data = json.load(open('input.json'))
OUT = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) for c in data['cores']]
FAC = 0.30

def frame(origin, angdeg):
    a=math.radians(angdeg)
    u=(math.cos(a),math.sin(a)); v=(-math.sin(a),math.cos(a))
    def W(s,t): return (origin[0]+s*u[0]+t*v[0], origin[1]+s*u[1]+t*v[1])
    def L(p):
        dx,dy=p[0]-origin[0],p[1]-origin[1]; return (dx*u[0]+dy*u[1],dx*v[0]+dy*v[1])
    return W,L
SWw,SWl=frame((11.28,0.25),39.06)
NEw,NEl=frame((27.5,11.54),45.04)

walls=[];labels=[];doors=[]
def wall(pts,t): walls.append({"path":[[round(p[0],2),round(p[1],2)] for p in pts],"thickness":t})
def label(p,typ,unit=None):
    d={"at":[round(p[0],2),round(p[1],2)],"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)
def door(p,w,kind): doors.append({"at":[round(p[0],2),round(p[1],2)],"width":w,"kind":kind})
WT=0.15; IW=0.12
CT_SW=9.06; CB_SW=7.66
CT_NE=8.88; CB_NE=7.48
def hwall(W,s0,s1,t,th=IW): wall([W(s0,t),W(s1,t)],th)
def vwall(W,s,t0,t1,th=IW): wall([W(s,t0),W(s,t1)],th)

for c in CORES:
    wall(list(c.exterior.coords),0.15)

def se_unit(W,cb,u,s_end):
    bot=-1.0; fr=4.3; spine=5.5
    vwall(W,0.3,bot,cb)
    vwall(W,s_end-0.3,bot,cb)
    vwall(W,13.3,bot,cb)
    hwall(W,0.3,13.3,fr)
    vwall(W,5.3,bot,fr)
    vwall(W,9.3,bot,fr)
    hwall(W,0.3,6.9,spine)
    vwall(W,3.9,spine,cb)
    vwall(W,6.9,spine,cb)
    label(W(2.8,2.3),'living',u)
    label(W(7.3,2.3),'bedroom',u)
    label(W(11.3,2.3),'bedroom',u)
    label(W(16.3,3.5),'balcony',u)
    label(W(2.1,6.5),'kitchen',u)
    label(W(5.4,6.5),'bathroom',u)
    label(W(10.1,6.5),'corridor',u)
    door(W(2.8,fr),0.9,'room')     # living->hall spine
    door(W(7.3,fr),0.85,'room')
    door(W(11.3,fr),0.85,'room')
    door(W(2.1,spine),0.85,'room') # kitchen->hall
    door(W(5.4,spine),0.85,'room') # bath->hall
    door(W(10.0,cb),0.95,'entrance')
    door(W(13.3,6.5),0.9,'room')   # balcony->hall

def nw_base(W,ct,u,s_end,s_ne,log_s,log_door):
    bot=ct; top=25.0
    vwall(W,s_ne,13.0,top)
    hwall(W,0.3,s_ne,17.3)
    label(W(log_s,18.4),'balcony',u)
    door(W(log_door,17.3),0.9,'room')
def nw_sw(W,ct,u,s_end):
    bot=ct
    nw_base(W,ct,u,s_end,18.2,5.0,6.2)
    vwall(W,-0.3,bot,14.3)
    vwall(W,18.65,bot,16.0)
    vwall(W,8.1,bot,11.03); vwall(W,10.28,bot,11.03)
    label(W(9.19,10.0),'corridor')
    door(W(9.19,bot),0.9,'room'); door(W(9.19,11.03),0.9,'room')
    # SW facade row s2.1..9.66 t13.7..17.3
    hwall(W,-0.3,5.6,13.7)
    vwall(W,2.1,13.7,17.3)
    vwall(W,5.6,13.7,17.3)
    label(W(3.8,15.5),'bedroom',u)
    label(W(7.6,15.5),'living',u)
    # SW back row
    vwall(W,3.5,bot,13.7); hwall(W,-0.3,3.5,11.5)
    label(W(1.6,12.6),'kitchen',u); label(W(1.6,10.3),'bathroom',u)
    # bridge s9.66..12.5 t16.08..17.3
    wall([W(9.66,16.08),W(9.66,17.3)],0)
    # NE living room s12.5..15.5 t bot..17.3 plus bridge arm (no internal corridor)
    hwall(W,15.5,18.65,11.5)
    vwall(W,15.5,11.5,17.3)
    label(W(14.0,14.5),'living',u); label(W(16.8,14.5),'bedroom',u)
    # NE back row: bath2 only
    vwall(W,15.5,bot,11.5)
    label(W(17.0,10.3),'bathroom',u)
    door(W(4.3,13.7),0.85,'room')
    door(W(3.5,12.6),0.85,'room'); door(W(3.5,10.3),0.85,'room')
    door(W(15.5,14.5),0.85,'room')
    door(W(15.5,10.3),0.85,'room'); door(W(5.0,bot),0.95,'entrance')
def nw_ne(W,ct,u,s_end):
    bot=ct
    nw_base(W,ct,u,s_end,17.72,14.0,12.0)
    vwall(W,-0.3,bot,14.3)
    vwall(W,19.5,bot,13.95)
    vwall(W,9.26,bot,10.81); vwall(W,11.51,bot,10.81)
    label(W(10.4,9.8),'corridor')
    door(W(10.4,bot),0.9,'room'); door(W(10.4,10.81),0.9,'room')
    # SW facade row s0.77..7.1 t13.5..17.3
    hwall(W,-0.3,3.9,13.5)
    vwall(W,0.77,13.5,17.3)
    vwall(W,3.9,13.5,17.3)
    label(W(2.3,15.2),'bedroom',u); label(W(5.5,15.2),'living',u)
    # SW back row
    vwall(W,2.3,bot,13.5); hwall(W,-0.3,2.3,11.5)
    label(W(1.2,12.5),'kitchen',u); label(W(1.2,10.2),'bathroom',u)
    # bridge s7.1..10.01 t15.9..17.3
    wall([W(7.1,15.9),W(7.1,17.3)],0)
    wall([W(10.01,15.9),W(10.01,17.3)],0)
    label(W(8.5,16.5),'corridor',u)
    # NE facade row s10.01..17.72 t13..17.3
    hwall(W,10.01,19.5,13.0)
    vwall(W,14.0,13.0,17.3)
    label(W(12.0,15.0),'living',u); label(W(15.8,15.0),'bedroom',u)
    # NE back row
    vwall(W,14.0,bot,13.0)
    label(W(12.5,11.0),'corridor',u); label(W(16.5,11.0),'bathroom',u)
    door(W(3.1,13.5),0.85,'room')
    door(W(2.3,12.5),0.85,'room'); door(W(2.3,10.2),0.85,'room')
    door(W(12.0,13.0),0.9,'room'); door(W(14.0,15.0),0.85,'room')
    door(W(14.0,11.0),0.85,'room'); door(W(5.0,bot),0.95,'entrance')
def corridor(W,ct,cb,s_end):
    wall([W(0.3,ct),W(s_end-0.3,ct)],WT)
    wall([W(0.3,cb),W(s_end-0.3,cb)],WT)
    vwall(W,0.3,cb,ct,WT)
    vwall(W,s_end-0.3,cb,ct,WT)
    label(W(s_end/2,(ct+cb)/2),'corridor')

corridor(SWw,CT_SW,CB_SW,19.65)
se_unit(SWw,CB_SW,0,19.65)
nw_sw(SWw,CT_SW,1,19.65)
corridor(NEw,CT_NE,CB_NE,19.85)
se_unit(NEw,CB_NE,3,19.85)
nw_ne(NEw,CT_NE,2,19.85)

lay={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(lay,open('layout.json','w'))

def convert(lay):
    inner=OUT.buffer(-lay['facade'],join_style=2)
    bands=[OUT.difference(inner)]
    for w in lay['walls']:
        if w['thickness']>0:
            bands.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    free=inner.difference(unary_union(CORES)).difference(unary_union(bands))
    zero=[LineString(w['path']) for w in lay['walls'] if w['thickness']==0]
    lines=unary_union([free.boundary]+zero)
    regions=[p for p in polygonize(lines) if free.covers(p.representative_point())]
    spaces=[]
    for lb in lay['labels']:
        pt=Point(lb['at']); hit=None
        for r in regions:
            if r.covers(pt): hit=r;break
        spaces.append((lb,hit))
    return regions,spaces
regions,spaces=convert(lay)
net={};rooms={}
for lb,r in spaces:
    if r is None: print('MISSED',lb);continue
    u=lb.get('unit')
    if lb['type']!='balcony' and u is not None: net[u]=net.get(u,0)+r.area
    rooms.setdefault(u,[]).append((lb['type'],round(r.area,2)))
for u in sorted(rooms,key=lambda x:(x is None,x)):
    print('unit',u,'net',round(net.get(u,0),2),rooms[u])
used=unary_union([r for _,r in spaces if r is not None])
inner=OUT.buffer(-FAC,join_style=2)
wb=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in walls if w['thickness']>0])
unused=inner.difference(unary_union(CORES)).difference(wb).difference(used)
print('unused',round(unused.area,2),'coverage',round(100*(OUT.area-unused.area)/OUT.area,2))
corr=sum(r.area for lb,r in spaces if r is not None and lb['type']=='corridor' and lb.get('unit') is None)
print('corr',round(corr,2),'share',round(100*corr/OUT.area,2))
