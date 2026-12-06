import json,math
dA=math.radians(26.5176); dB=math.radians(21.36)
def R(th,x,y): c,s=math.cos(th),math.sin(th); return [round(x*c-y*s,2), round(x*s+y*c,2)]
def A(x,y): return R(dA,x,y)
def B(x,y): return R(dB,x,y)
W=[];LB=[];D=[]
def wall(pts,t): W.append({"path":pts,"thickness":t})
def lab(p,t,u=None):
    d={"at":p,"type":t}
    if u is not None: d["unit"]=u
    LB.append(d)
def door(p,w=0.9,k='room'): D.append({"at":p,"width":w,"kind":k})
DM=0.3; CW=0.25; PT=0.12
exec(open('plan.py').read())
json.dump({"facade":0.3,"walls":W,"labels":LB,"doors":D},open('layout.json','w'))
