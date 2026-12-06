import sys, json
sys.path.insert(0,'/home/agent/work/tools')
from geom import *
from shapely.geometry import LineString, Point
FAC=0.35
DM=0.25
OFF=OUTR.buffer(-FAC/2,join_style=2).exterior
def ray(p,d):
    seg=LineString([p,(p[0]+d[0]*40,p[1]+d[1]*40)])
    inter=seg.intersection(OFF)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    pts=[q for q in pts if q.geom_type=='Point']
    q=min(pts,key=lambda q:Point(p).distance(q))
    return (q.x,q.y)
Wd=lambda y:ray((4.0 if y<30.7 else (6.5 if y<63.5 else 9.0),y),(-1,0))
Ed=lambda x,y:ray((x,y),(1,0))
walls=[];labels=[];doors=[]
def w(path,t=0.1): walls.append((path,t))
def lb(x,y,t,u=None): labels.append(((x,y),t,u))
def dr(x,y,wd=0.8,k='room'): doors.append(((x,y),wd,k))
U=dict(A=0,D=1,E=2,F=3,B=4,G=5,H=6,I=7,J=8)
# ---------- unit A
u=U['A']
w([(4.16,2.3),(4.16,7.53)])
w([Wd(4.95),(4.16,4.95)])
w([(2.81,4.95),(2.81,11.0)])
w([Wd(8.9),(2.81,8.9)])
w([Wd(11.0),(3.7,11.0),(3.7,10.3),(4.16,10.3)],DM)
w([(4.16,6.0),(7.0,6.0),(7.0,7.53)],0)
lb(1.9,3.6,'bedroom',u); lb(1.2,6.7,'bedroom',u); lb(1.2,9.9,'bathroom',u)
lb(3.45,7.0,'corridor',u); lb(6.2,4.0,'living',u); lb(5.6,6.7,'kitchen',u)
dr(4.16,9.0,0.9,'entrance'); dr(3.45,4.95); dr(2.81,6.3); dr(2.81,9.9); dr(4.16,5.5)
# ---------- unit B (4.5)
u=U['B']
w([(3.7,11.0),(3.7,17.3)])
w([(5.25,10.0),(5.25,15.6)])
w([Wd(14.1),(3.7,14.1)])
w([Wd(17.3),(3.7,17.3)])
w([(5.25,12.0),Ed(5.25,12.0)])
w([(5.25,15.6),Ed(5.25,15.6)])
w([(3.7,15.6),(5.25,15.6)],0)
w([(2.6,17.3),(2.6,20.95)],0)
w([Wd(20.95),(4.15,20.95)],DM)
lb(4.45,13.0,'corridor',u); lb(1.7,12.6,'bedroom',u); lb(1.7,15.7,'bedroom',u)
lb(6.7,11.0,'bathroom',u); lb(6.7,13.8,'bedroom',u); lb(5.5,18.5,'living',u); lb(1.2,19.2,'kitchen',u)
dr(4.6,10.3,0.8,'entrance'); dr(3.7,12.6); dr(3.7,15.0); dr(5.25,11.0); dr(5.25,13.6)
# ---------- N-type template (D,F,H)
def ntype(u,xw,xs,ys0,ys1,cut,entr_y):
    xh=xs-1.35
    w([Wd(ys0+2.5),(xh,ys0+2.5)])
    w([(xh,ys0),(xh,ys1+3.4)])
    w([Wd(ys1+3.4),(xs,ys1+3.4)])
    w([(xs,ys1),(xs,cut)])
    w([(xs,ys1+1.58),(xs+3.35,ys1+1.58),(xs+3.35,ys1)],0)
    lb((xw+xh)/2,ys0+1.2,'bathroom',u); lb((xw+xh)/2,ys0+4.2,'bedroom',u)
    lb(xh+0.6,ys0+3.5,'corridor',u); lb((xw+xs)/2,ys1+4.4,'bedroom',u)
    lb(xs+2.0,ys1+3.4,'living',u); lb(xs+1.6,ys1+0.8,'kitchen',u)
    dr(xs,entr_y,0.9,'entrance'); dr(xh,ys0+1.1); dr(xh,ys0+4.2); dr(xs-0.7,ys1+3.4); dr(xs,ys1+2.5)
# ---------- S-type template (E,G,I)
def stype(u,xw,yn,ym,xn,cut):
    x1=xw+3.69; x2=xw+5.34; xc=xw-0.15
    w([(x1,yn),(x1,yn-5.15)])
    w([(x2,ym),(x2,yn-3.15)])
    w([(x2,yn-3.15),Ed(x2,yn-3.15)])
    w([Wd(yn-3.15),(x1,yn-3.15)])
    w([Wd(yn-5.15),(x1,yn-5.15)])
    w([(x1,yn-4.45),(x2,yn-4.45),(x2,yn-3.15)],0)
    w([(x1,cut),(x1,yn-5.15)],0)
    lb(xw+1.8,yn-1.5,'bedroom',u); lb(xw+1.8,yn-4.1,'bathroom',u); lb((x1+x2)/2,yn-2.0,'corridor',u)
    lb(x2+1.5,yn-1.5,'bedroom',u); lb(xw+1.8,yn-6.0,'kitchen',u); lb(x2+0.9,yn-5.6,'living',u)
    dr(xn,yn,0.8,'entrance'); dr(x1,yn-1.5); dr(x1,yn-3.75); dr(x2,yn-1.6)
cDE=29.75; cFG=46.45; cHI=62.8
# D (S2)
ntype(U['D'],-0.24,4.15,20.95,23.72,cDE,22.3)
w([(2.41,30.71),(2.41,cDE),Ed(3,cDE)],DM)
# E (S3 south)
stype(U['E'],2.56,37.45,37.74,7.37,cDE)
w([Wd(37.45),(6.89,37.45)],DM)
# F (S3 north)
ntype(U['F'],2.56,6.89,37.45,40.2,cFG,39.0)
w([Wd(cFG),Ed(3,cFG)],DM)
# G (S4 south)
stype(U['G'],2.56,53.8,54.09,7.38,cFG)
w([Wd(53.8),(6.9,53.8)],DM)
# H (S4 north)
ntype(U['H'],2.56,6.9,53.8,56.58,cHI,55.3)
w([Wd(cHI),Ed(3,cHI)],DM)
# I (S5 south)
stype(U['I'],5.76,70.32,70.62,10.61,cHI)
w([Wd(70.32),(10.1,70.32)],DM)
# J (north)
u=U['J']
w([Wd(73.08),(10.1,73.08)],DM)
w([(9.55,73.08),ray((9.55,76),(0,1))])
w([Wd(76.2),(9.55,76.2)])
w([(11.4,73.08),(11.4,75.35)])
w([(11.4,75.35),Ed(11.4,75.35)])
w([(11.4,75.35),ray((11.4,76),(0,1))],0)
w([(9.55,77.2),(11.4,77.2)],0)
lb(7.6,74.7,'bedroom',u); lb(7.6,78.1,'bedroom',u); lb(10.5,75.5,'corridor',u)
lb(12.8,74.2,'bathroom',u); lb(12.8,77.7,'living',u); lb(10.5,78.6,'kitchen',u)
dr(10.75,73.08,0.9,'entrance'); dr(9.55,74.6); dr(9.55,76.75); dr(11.4,74.2)
lb(7.9,71.7,'corridor'); dr(10.1,71.7,1.0,'room')
# ---------- core rings (original frame)
out_walls=[]
for t,p in core_polys():
    ring=Polygon(p.exterior).buffer(0.1,join_style=2).exterior
    pts=[(round(x,2),round(y,2)) for x,y in ring.coords]
    out_walls.append({'path':[list(q) for q in pts],'thickness':0.2})
def R2(p): q=unrot(p); return [round(q[0],2),round(q[1],2)]
for path,t in walls:
    out_walls.append({'path':[R2(p) for p in path],'thickness':t})
out={'facade':FAC,'walls':out_walls,
 'labels':[dict(at=R2(p),type=t,**({'unit':u} if u is not None else {})) for p,t,u in labels],
 'doors':[dict(at=R2(p),width=wd,kind=k) for p,wd,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
