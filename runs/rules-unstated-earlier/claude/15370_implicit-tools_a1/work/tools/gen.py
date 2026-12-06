import json, sys
from shapely.geometry import Polygon, LineString
from ev import O, evaluate, render_svg
P=dict(f=0.45, Yab=18.7, Ybc=39.0, ymA=8.77, ymB=28.8, ymC=48.9)
P.update({k:float(v) for k,v in (a.split('=') for a in sys.argv[1:])})
f=P['f']; FC=O.buffer(-f/2,join_style=2)
def ext(p0,p1):
    # extend segment p0->p1 endpoints given as 'F' to facade centreline
    pass
def X(y,side):
    ln=LineString([(-5,y),(25,y)]).intersection(FC)
    xs=[c[0] for g in getattr(ln,'geoms',[ln]) for c in g.coords]
    return round(min(xs) if side=='W' else max(xs),3)
def Y(x,side):
    ln=LineString([(x,-5),(x,65)]).intersection(FC)
    ys=[c[1] for g in getattr(ln,'geoms',[ln]) for c in g.coords]
    return round(min(ys) if side=='S' else max(ys),3)
walls=[];labels=[];doors=[]
def h(y,x0,x1,t=0.12):
    if x0=='W': x0=X(y,'W')
    if x1=='E': x1=X(y,'E')
    walls.append({'path':[[round(x0,2),round(y,2)],[round(x1,2),round(y,2)]],'thickness':t})
def v(x,y0,y1,t=0.12):
    if y0=='S': y0=Y(x,'S')
    if y1=='N': y1=Y(x,'N')
    walls.append({'path':[[round(x,2),round(y0,2)],[round(x,2),round(y1,2)]],'thickness':t})
def lab(x,y,t,u=None):
    d={'at':[round(x,2),round(y,2)],'type':t}
    if u is not None: d['unit']=u
    labels.append(d)
def door(x,y,w=0.8,k='room'): doors.append({'at':[round(x,2),round(y,2)],'width':w,'kind':k})
T=0.25
Yab,Ybc,ymA,ymB,ymC=P['Yab'],P['Ybc'],P['ymA'],P['ymB'],P['ymC']
# ---------- Block A
h(7.385,9.65,'E',T); h(10.155,9.65,'E',T); v(9.775,7.26,10.28,T); h(ymA,'W',9.775,T)
lab(10.9,8.8,'corridor')
# unit 0 south
u=0
h(4.4,'W',12.0); h(4.4,12.0,'E',0); v(8.6,'S',4.4); v(12.0,4.4,7.385); v(7.0,4.4,ymA); h(5.6,7.0,9.775); v(9.775,5.6,7.385)
lab(6.7,2.4,'bedroom',u); lab(10.3,2.4,'living',u); lab(14,5.8,'kitchen',u); lab(10.9,5.8,'corridor',u); lab(5.6,6.5,'bedroom',u); lab(8.4,7.0,'bathroom',u)
door(10.9,7.385,1.0,'entrance'); door(7.8,4.4); door(10.9,4.4,0.9); door(7.0,5.0); door(8.4,5.6)
# unit 1 north
u=1
v(7.2,ymA,13.6); h(12.4,7.2,9.775); v(9.775,10.155,12.4); v(12.0,10.155,13.6); h(13.6,'W','E'); v(8.2,13.6,Yab)
h(15.8,8.2,11.2,0); v(11.2,15.8,Yab,0); h(Yab,'W','E',0.3)
lab(5.7,11.5,'bedroom',u); lab(8.5,10.8,'bathroom',u); lab(10.9,11.5,'corridor',u); lab(14,11.8,'bedroom',u); lab(6.5,16,'bedroom',u); lab(13,15.5,'living',u); lab(9.7,17.3,'kitchen',u)
door(10.9,10.155,1.0,'entrance'); door(7.2,13.0); door(8.5,12.4); door(12.0,11.3); door(7.7,13.6); door(10.5,13.6,0.9)
# ---------- Block B
h(27.385,7.25,'E',T); h(30.235,7.25,'E',T); v(7.375,27.26,30.36,T); h(ymB,'W',7.375,T)
lab(8.5,28.8,'corridor')
u=3
Yh=P.get('Yh3',24.0); Yl=Yh-1.2
h(Yh,'W',7.375); h(Yh,9.6,'E'); v(7.0,Yab,Yh); h(Yl,7.0,12.5); v(12.5,Yl,Yh); v(9.8,Yab,Yl,0)
v(7.375,Yh,27.385); v(9.6,Yh,27.385); v(11.3,Yh,27.385)
lab(5.3,Yh+1.5,'bedroom',u); lab(8.5,Yh+1.5,'corridor',u); lab(10.45,Yh+1.5,'bathroom',u); lab(13,Yh+1.5,'bedroom',u)
lab(5.3,Yab+2,'bedroom',u); lab(8.4,Yab+2,'kitchen',u); lab(12.5,Yab+2,'living',u)
door(8.5,27.385,1.0,'entrance'); door(7.375,Yh+0.8); door(10.45,Yh); door(11.9,Yh); door(7.0,Yl+0.6); door(8.5,Yl,0.9)
u=2
Yh2=P.get('Yh2',33.0); Ya=Yh2-1.2; Xb=P.get('Xb2',5.2); Xl=P.get('Xl2',6.4)
v(9.6,30.235,Yh2); h(Yh2,9.6,'E',0); h(Yh2,'W',9.6); v(Xb,ymB,Yh2); h(Ya,Xb,7.375); v(7.375,30.235,Ya); v(Xl,Yh2,Ybc)
h(Ybc,'W','E',0.3)
Lg2x=P.get('Lg2x',10.6); Lg2y=P.get('Lg2y',Ybc-3.9)
v(Lg2x,Lg2y,Ybc); h(Lg2y,Lg2x,'E')
lab((Lg2x+13.4)/2,Lg2y+1.5,'balcony',2); door(Lg2x,Lg2y+1.2,0.9)
lab(8.5,31.5,'corridor',u); lab(11.5,31.5,'kitchen',u); lab(Xb+1.1,30.5,'bathroom',u); lab(Xb-1.3,31.5,'bedroom',u)
lab(Xl-1.5,Yh2+2,'bedroom',u); lab(Xl+3,Yh2+2,'living',u)
door(8.5,30.235,1.0,'entrance'); door(Xb,Ya+0.6); door(Xb+1.1,Ya); door(Xl-0.5,Yh2); door(8.5,Yh2,0.9)
# ---------- Block C
h(47.455,5.35,'E',T); h(50.275,5.35,'E',T); v(5.475,47.33,50.4,T); h(ymC,'W',5.475,T)
lab(6.6,48.9,'corridor')
u=4
Yl4=P.get('Yl4',44.0); Yb4=P.get('Yb4',45.6); Xk4=P.get('Xk4',7.6); Lg4=P.get('Lg4',10.2)
h(Yl4,'W','E'); v(5.475,Yl4,47.455); v(7.7,Yl4,47.455); h(Yb4,'W',5.475); v(Xk4,Ybc,Yl4,0); v(Lg4,Ybc,Yl4)
lab(3.5,Yb4+1.5,'bedroom',u); lab(3.5,(Yl4+Yb4)/2,'bathroom',u); lab(6.6,45.5,'corridor',u); lab(10.2,45.5,'bedroom',u)
lab(4.5,Ybc+1.8,'living',u); lab((Xk4+Lg4)/2,Ybc+1.8,'kitchen',u); lab(11.5,Ybc+1.8,'balcony',u)
door(6.6,47.455,1.0,'entrance'); door(5.475,Yb4+0.7); door(5.475,(Yl4+Yb4)/2); door(7.7,45.5); door(6.6,Yl4,0.9); door(Lg4,Ybc+1.5,0.9)
u=5
Yk5=P.get('Yk5',53.0)
v(7.7,50.275,Yk5); h(Yk5,7.7,'E',0); h(Yk5,'W',7.7); v(4.6,Yk5,'N'); v(3.6,ymC,Yk5); h(51.8,3.6,5.475); v(5.475,50.275,51.8)
lab(6.6,51.5,'corridor',u); lab(9.7,51.7,'kitchen',u); lab(2.0,51,'bedroom',u); lab(4.5,50.6,'bathroom',u); lab(2.8,55,'bedroom',u); lab(8,55,'living',u)
door(6.6,50.275,1.0,'entrance'); door(3.6,52.4); door(4.1,Yk5); door(4.5,51.8); door(6.6,Yk5,0.9)
L={'facade':f,'walls':walls,'labels':labels,'doors':doors}
json.dump(L,open('/home/agent/work/tools/cand.json','w'))
polys,lb,iss=evaluate(L)
render_svg(L,polys,lb,'/home/agent/work/tools/plan.svg')
