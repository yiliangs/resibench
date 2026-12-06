import json, math
from shapely.geometry import Polygon, LineString, Point
from frame import to_world, to_local, D
F=0.45
outline=Polygon(D['outline'])
walls=[]; labels=[]; doors=[]
def W(pts,t): walls.append({"path":[list(to_world(p)) for p in pts],"thickness":t})
def ray_end(a,b):
    # extend from a through b far, find first outline hit, back off F/2
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; n=math.hypot(dx,dy); dx/=n; dy/=n
    la=to_world(a); far=to_world((ax+dx*20,ay+dy*20))
    ls=LineString([la,far]); inter=ls.intersection(outline.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(inter.geoms)
    d=min(Point(la).distance(p) for p in pts)
    d=d - F/2
    lu=to_local(la)
    return (ax+dx*(d), ay+dy*(d))
UNITS=[(0,11.13,-1,11.13,True),(1,11.13,1,10.935,False),(2,32.98,-1,10.915,False),(3,32.98,1,11.13,True)]
UE=13.13
LB=1.9
def uv(k,p):
    _,vs,sg,L,fac=UNITS[k]; return (p[0], vs+sg*p[1])
def unit(k):
    _,vs,sg,L,fac=UNITS[k]
    def P(u,w): return uv(k,(u,w))
    def wall(pts,t,fa=False,fb=False):
        pts=[P(*p) for p in pts]
        if fa: pts[0]=ray_end(pts[1],pts[0])
        if fb: pts[-1]=ray_end(pts[-2],pts[-1])
        W(pts,t)
    def lab(u,w,ty): labels.append({"at":list(to_world(P(u,w))),"type":ty,"unit":k})
    def door(u,w,wd,kind="room"): doors.append({"at":list(to_world(P(u,w))),"width":wd,"kind":kind})
    far_fac = fac
    Lw = L  # far wall centre (party) or facade ray
    def far(u0,w0,t):  # wall from (u0,w0) to far end
        wall([(u0,w0),(u0,L)],t,fb=fac)
    # lobby side wall (demising unit/lobby/stair)
    wall([(6.95,LB),(9.3,LB),(9.3,1.365),(13.9,1.365)],0.3)
    # bed3 / bath
    wall([(3.9,0),(3.9,3.5)],0.2)
    wall([(3.9,2.3),(6.95,2.3)],0.15)
    wall([(6.95,LB),(6.95,2.3)],0.15)
    # Y1 living boundary
    wall([(-1,3.5),(6.95,3.5)],0.25,fa=True)
    # B column
    wall([(5.2,3.5),(5.2,L-3.5)],0.2)
    wall([(6.95,3.5),(6.95,L-3.5)],0.25)
    wall([(5.2,L-3.5),(6.95,L-3.5)],0.15)
    wall([(5.2,5.9),(6.95,5.9)],0.12)
    # zero walls
    wall([(6.95,L-3.5),(9.3,L-3.5)],0)
    far(5.2,L-3.5,0)
    # D zone
    far(9.3,LB,0.25)
    wall([(9.3,5.5),(15,5.5)],0.2,fb=True)
    # labels
    lab(2.0,1.7,'bedroom'); lab(5.4,1.2,'bathroom'); lab(5.4,2.9,'corridor'); #lab(8.1,4.5,'corridor')
    lab(6.1,4.7,'bathroom'); lab(6.1,6.8,'storeroom'); lab(2.6,L-3.0,'living'); lab(7.2,L-1.8,'kitchen')
    lab(11.3,3.4,'bedroom'); lab(11.3,L-2.6,'bedroom')
    # doors
    door(7.95,LB,1.0,'entrance')
    door(3.9,2.9,0.8); door(5.6,2.3,0.8); door(4.5,3.5,0.9)
    door(6.95,4.7,0.8); door(6.95,6.8,0.8)
    door(9.3,2.9,0.8); door(9.3,6.4,0.8)
for k in range(4): unit(k)
def Wl(pts,t,fa=False,fb=False):
    pts=list(pts)
    if fa: pts[0]=ray_end(pts[1],pts[0])
    if fb: pts[-1]=ray_end(pts[-2],pts[-1])
    W(pts,t)
# demising walls between 0/1 and 2/3 (embedding shafts), lobby west walls
for vs in (11.13,32.98):
    Wl([(1,vs),(6.95,vs)],0.4,fa=True)
    Wl([(6.95,vs-LB),(6.95,vs+LB)],0.3)
    labels.append({"at":list(to_world((7.9,vs))),"type":"corridor"})
# party wall
Wl([(1,22.065),(12,22.065)],0.35,fa=True,fb=True)
Wl([(4.9,22.065),(7.2,22.065)],0.7)
# facade shafts
Wl([(4.9,0.45),(7.2,0.45)],0.3)
Wl([(4.9,43.66),(7.2,43.66)],0.3)
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
