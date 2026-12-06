import json, math
d=json.load(open('/home/agent/work/input.json'))
th=math.atan2(-2.08,12.96); c,s=math.cos(th),math.sin(th)
def G(p):
    x,y=p; return [round(x*c-y*s,2), round(x*s+y*c,2)]
def L(p):
    x,y=p; return (x*c+y*s, -x*s+y*c)
FAC=0.3
walls=[]; labels=[]; doors=[]
def W(pts,t): walls.append((pts,t))
def lab(p,ty,u=None): labels.append((p,ty,u))
def door(p,w,k='room'): doors.append((p,w,k))
YM=13.335  # mirror line
def unitA(u, tf):
    # tf: function mapping local module coords -> local floor coords
    T=lambda pts:[tf(p) for p in pts]
    W(T([(0.75,9.6),(7.75,9.6)]),0.12)
    W(T([(5.0,9.6),(5.0,11.3)]),0.12)
    W(T([(5.0,2.36),(5.0,9.65)]),0)
    W(T([(4.9,5.4),(7.75,5.4)]),0)
    W(T([(7.75,2.36),(7.75,9.6)]),0.15)
    W(T([(7.75,5.0),(9.46,5.0)]),0.12)
    W(T([(9.46,2.36),(9.46,11.3)]),0.2)
    W(T([(9.46,6.2),(13.6,6.2)]),0.12)
    W(T([(9.46,9.5),(14.4,9.5)]),0.12)
    W(T([(11.7,9.5),(11.7,11.955)]),0.1)
    W(T([(0.77,5.76),(0.77,9.54)]),0.3)   # bay -> balcony
    # labels
    lab(tf((3,4.5)),'living',u); lab(tf((6.4,4)),'kitchen',u); lab(tf((6.4,7.5)),'dining',u)
    lab(tf((8.6,3.7)),'storeroom',u); lab(tf((8.6,7.5)),'corridor',u)
    lab(tf((11.5,4.3)),'bedroom',u); lab(tf((11.5,7.8)),'bedroom',u); lab(tf((3,11.5)),'bedroom',u)
    lab(tf((10.6,10.7)),'bathroom',u); lab(tf((12.9,10.7)),'bathroom',u)
    lab(tf((0.25,7.65)),'balcony',u)
    door(tf((8.4,11.3)),1.0,'entrance')
    door(tf((5.0,10.45)),0.9); door(tf((6.4,9.6)),0.9)
    door(tf((9.46,5.6)),0.9); door(tf((9.46,7.9)),0.9); door(tf((9.46,10.45)),0.8)
    door(tf((12.7,9.5)),0.8); door(tf((8.6,5.0)),0.8); door(tf((0.77,7.65)),0.9)
def module(off,ua,ub):
    t0=lambda p:(p[0],p[1]+off)
    t1=lambda p:(p[0],2*YM-p[1]+off)
    unitA(ua,t0); unitA(ub,t1)
    # lobby
    W([t0((5.0,11.3)),t0((9.46,11.3))],0.25)
    W([t0((9.46,11.3)),t0((9.46,11.955))],0.2)
    W([t0((9.46,11.955)),t0((14.6,11.955))],0.25)
    W([t1((5.0,11.3)),t1((9.46,11.3))],0.25)
    W([t1((9.46,11.3)),t1((9.46,11.955))],0.2)
    W([t1((9.46,11.955)),t1((14.6,11.955))],0.25)
    W([t0((5.0,11.3)),t1((5.0,11.3))],0.25)
    W([t0((0.75,YM)),t0((5.0,YM))],0.25)
    lab(t0((8.5,12.6)),'corridor')
module(0,0,1); module(21.85,2,3)
W([(0.75,24.26),(13.6,24.26)],0.3)
# shaft rings
out={"facade":FAC,"walls":[],"labels":[],"doors":[]}
from shapely.geometry import Polygon
for co in d['cores']:
    if co['type']!='shaft': continue
    P=Polygon(co['polygon']).buffer(0.05,join_style=2)
    out['walls'].append({"path":[[round(x,2),round(y,2)] for x,y in P.exterior.coords],"thickness":0.1})
for pts,t in walls: out['walls'].append({"path":[G(p) for p in pts],"thickness":t})
for p,ty,u in labels:
    e={"at":G(p),"type":ty}
    if u is not None: e['unit']=u
    out['labels'].append(e)
for p,w,k in doors: out['doors'].append({"at":G(p),"width":w,"kind":k})
json.dump(out,open('/home/agent/work/layout.json','w'))
