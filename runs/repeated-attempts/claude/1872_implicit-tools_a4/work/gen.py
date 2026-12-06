import json, math
d=json.load(open('inp.json'))
th=math.atan2(-31.64,28.11); c,s=math.cos(th),math.sin(th); O=(0.0,31.64)
def G(p):  # local->global
    u,v=p; return [round(O[0]+u*c-v*s,2), round(O[1]+u*s+v*c,2)]

# piecewise-linear west->east map
K=[(0.0,42.32),(6.07,36.29),(8.42,33.88),(20.01,22.32),(21.17,21.17),(30,12.34)]
def g(u):
    for (a,A),(b,B) in zip(K,K[1:]):
        if a<=u<=b: return A+(u-a)*(B-A)/(b-a)
    raise ValueError(u)

def half(mid, Vb, B1=14.0, Xa=7.7):
    W=[];L=[];D=[]
    def w(path,t): W.append((path,t))
    def l(at,typ,unit): L.append((at,typ,unit))
    def dr(at,wd,k='room'): D.append((at,wd,k))
    # structural
    w([(5.97,Vb),(5.97,4.35),(Xa,4.35),(Xa,0.15)],0.2)
    w([(8.545,7.94),(8.545,4.35)],0.1)
    w([(5.87,Vb),(8.645,Vb)],0.4)
    w([(7.6,Vb),(7.6,6.94)],0.6)
    w([(B1,0.15),(B1,11.49)],0.2)
    w([(19.91,6.9),(19.91,4.4)],0.2)
    w([(19.81,6.9),(21.17,6.9)],0.32)
    w([(mid,6.9),(mid,0.15)],0.2)
    # P0
    w([(4.45,0.15),(4.45,8.95)],0.1)
    w([(4.45,4.35),(5.97,4.35)],0.1)
    w([(0.15,6.3),(4.45,6.3)],0.1)
    w([(0.15,4.4),(4.45,4.4)],0.0)
    w([(0.15,8.95),(4.45,8.95)],0.1)
    w([(3.45,8.95),(3.45,12.78)],0.1)
    w([(3.45,10.05),(5.97,10.05)],0.1)
    l((2.3,2.3),'living','P0'); l((2.3,5.3),'kitchen','P0'); l((2.3,7.6),'bedroom','P0')
    l((1.8,10.8),'bedroom','P0'); l((4.7,11.3),'bathroom','P0'); l((5.2,7.0),'corridor','P0')
    l(((4.5+Xa)/2,2.2),'bedroom','P0')
    dr((5.97,8.95),1.0,'entrance'); dr((4.45,5.35),0.8); dr((4.45,7.6),0.8); dr((3.45,9.5),0.8)
    dr((4.95,10.05),0.7); dr((5.2,4.35),0.8)
    # P1
    B1i=B1-0.1; bm=(Xa+0.1+B1i)/2; bs=bm+1.15
    w([(Xa,4.35),(B1,4.35)],0.1)
    w([(5.97,5.55),(8.545,5.55)],0.1)
    w([(bm,0.15),(bm,4.35)],0.1)
    w([(10.0,5.55),(10.0,10.05)],0.1)
    w([(8.545,10.05),(10.0,10.05)],0.1)
    w([(10.0,5.55),(bs,5.55)],0.1)
    w([(bs,4.35),(bs,5.55)],0.1)
    w([(10.0,7.4),(B1,7.4)],0.0)
    l((bm-1.5,2.2),'bedroom','P1'); l((bm+1.5,2.2),'bedroom','P1'); l((6.6,6.5),'bathroom','P1')
    l((7.2,5.0),'storeroom','P1'); l((9.3,7.0),'corridor','P1'); l((B1i-0.9,6.4),'kitchen','P1')
    l((B1i-1.8,9.2),'living','P1')
    dr((8.545,8.95),1.0,'entrance'); dr((8.545,6.8),0.8); dr((8.545,4.95),0.7)
    dr((bm-1.0,4.35),0.8); dr((bm+0.6,4.35),0.8); dr((10.0,6.5),0.9)
    # P2
    w([(18.15,0.15),(18.15,7.35)],0.1)
    w([(18.15,4.4),(mid,4.4)],0.1)
    w([(B1,4.4),(18.15,4.4)],0.0)
    w([(B1,7.35),(18.15,7.35)],0.1)
    w([(17.35,7.35),(17.35,11.49)],0.1)
    w([(17.35,8.95),(19.91,8.95)],0.1)
    l((16.1,2.3),'living','P2'); l((16.1,5.8),'kitchen','P2'); l((15.7,9.3),'bedroom','P2')
    l((18.6,10.2),'bathroom','P2'); l((18.9,6.0),'corridor','P2'); l((19.4,2.3),'bedroom','P2')
    l((20.5,5.6),'storeroom','P2')
    dr((19.91,7.65),1.0,'entrance'); dr((18.15,5.9),0.9); dr((19.0,4.4),0.8); dr((19.91,5.6),0.7)
    dr((17.35,8.1),0.8); dr((18.6,8.95),0.7)
    return W,L,D

PW=21.0
west=half(PW,8.14,B1=14.1,Xa=7.8)
# east: choose mid' so g(mid')=PW
midE=21.17+(21.17-PW)*(1.16/1.15)
east=half(midE,8.12,B1=14.05,Xa=7.8)
umap={'P0':1,'P1':0,'P2':2}; umapE={'P0':5,'P1':4,'P2':3}
walls=[];labels=[];doors=[]
for (W,L,D),f,um in [(west,lambda u:u,umap),(east,g,umapE)]:
    for path,t in W:
        walls.append({"path":[G((f(u),v)) for u,v in path],"thickness":t})
    for at,typ,un in L:
        labels.append({"at":G((f(at[0]),at[1])),"type":typ,"unit":um[un]})
    for at,wd,k in D:
        doors.append({"at":G((f(at[0]),at[1])),"width":wd,"kind":k})
# core rings
from shapely.geometry import Polygon
from shapely.geometry import Point
rings=[]
for k in d['cores']:
    st=k['type']=='staircase'; h=0.1 if st else 0.05
    P=Polygon(k['polygon']).buffer(h,join_style=2).simplify(0.005)
    ring=[[round(x,2),round(y,2)] for x,y in P.exterior.coords]
    walls.append({"path":ring,"thickness":2*h})
    if st: rings.append(P.exterior)
for dd in doors:
    if dd['kind']=='entrance':
        p=Point(dd['at']); r=min(rings,key=lambda R:R.distance(p))
        q=r.interpolate(r.project(p)); dd['at']=[round(q.x,2),round(q.y,2)]
out={"facade":0.3,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
print(len(walls),len(labels),len(doors))
