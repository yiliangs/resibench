import json
from tf import tg, D
W=[];L=[];DR=[]
def wall(pts,t=0.12): W.append((pts,t))
def lab(p,typ,unit=None): L.append((p,typ,unit))
def door(p,w,kind='room'): DR.append((p,w,kind))
TOPM=11.5  # wall end in middle top facade
BOT=0.15
# core walls
wall([(5.93,12.75),(5.93,6.9),(8.55,6.9),(8.55,11.75)],0.2)
wall([(19.80,TOPM),(19.80,6.65),(22.50,6.65),(22.50,TOPM)],0.2)
wall([(33.78,12.8),(33.78,6.9),(36.35,6.9),(36.35,12.8)],0.2)
# party walls
wall([(7.24,BOT),(7.24,6.9)],0.2)
wall([(14.2,BOT),(14.2,TOPM)],0.2)
wall([(21.15,BOT),(21.15,6.65)],0.2)
wall([(28.14,BOT),(28.14,TOPM)],0.2)
wall([(35.07,BOT),(35.07,6.9)],0.2)

def mid(unit,s,p,b,cb,d,T=11.33):
    X1=s+d*1.4; Xk=p-d*2.3; Xb=X1+d*0.85
    wall([(b,4.4),(p,4.4)])
    wall([(Xb,BOT),(Xb,4.4)])
    wall([(s,4.4),(s,cb)])
    wall([(X1,5.6),(Xk,5.6)])
    wall([(X1,5.6),(X1,T+0.17)])
    wall([(X1,7.3),(Xk,7.3)])
    wall([(Xk,7.3),(p,7.3)],0)
    wall([(Xk,4.4),(Xk,7.3)])
    door((s,9.2),1.0,'entrance')
    door((X1,10.3),0.9)
    door(((X1+Xk)/2,5.6),0.8)
    door((s+d*0.7,4.4),0.8)
    door(((Xb+Xk)/2,4.4),0.8)
    door((s,(4.4+cb)/2),0.7)
    c=lambda a,b_:(a+b_)/2
    lab((c(X1,p),9.3),'living',unit)
    lab((c(Xk,p),5.85),'kitchen',unit)
    lab((c(X1,Xk),6.45),'bathroom',unit)
    lab((s+d*0.7,6.5),'corridor',unit)
    lab((c(b,Xb),2.3),'bedroom',unit)
    lab((c(Xb,p),2.3),'bedroom',unit)
    lab((c(b,s),(4.4+cb)/2),'storeroom',unit)

def end(unit,u0,s,b,d,T):
    Xc=u0+d*3.1; Xh=Xc+d*1.4
    wall([(Xc,BOT),(Xc,T+0.15)])
    wall([(u0-d*0.15,4.6),(Xc,4.6)])
    wall([(Xc,4.6),(b,4.6)],0)
    wall([(Xh,6.9),(s,6.9)])
    wall([(u0-d*0.15,8.6),(Xc,8.6)])
    wall([(Xh,8.6),(s,8.6)])
    wall([(Xh,4.6),(Xh,8.6)])
    wall([(Xc,10.8),(s,10.8)])
    door((s,9.7),1.0,'entrance')
    door((Xc,9.7),0.8); door((Xc,6.6),0.8); door((Xc,2.4),0.8)
    door(((Xh+s)/2,8.6),0.7); door(((Xc+s)/2,10.8),0.8)
    c=lambda a,b_:(a+b_)/2
    lab((c(u0,Xc),10.6),'bedroom',unit)
    lab((c(u0,Xc),6.6),'bedroom',unit)
    lab((c(u0,Xc),2.4),'bedroom',unit)
    lab((c(Xc,b),2.4),'living',unit)
    lab((c(Xh,b),5.75),'kitchen',unit)
    lab((c(Xc,Xh),6.6),'corridor',unit)
    lab((c(Xc,s),9.7),'corridor',unit)  # same space as above; drop one
    L.pop()
    lab((c(Xh,s),7.75),'bathroom',unit)
    lab((c(Xc,s),11.7),'bathroom',unit)

end(1,0.3,5.93,7.24,1,12.6)
mid(0,8.55,14.2,7.24,6.9,1)
mid(2,19.80,14.2,21.15,6.65,-1)
mid(3,22.50,28.14,21.15,6.65,1)
mid(4,33.78,28.14,35.07,6.9,-1)
end(5,42.03,36.35,35.07,-1,12.64)

r=lambda p:[round(c,2) for c in tg(p)]
out={"facade":0.3,
 "walls":[{"path":[r(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict({"at":r(p),"type":ty},**({"unit":u} if u is not None else {})) for p,ty,u in L],
 "doors":[{"at":r(p),"width":w,"kind":k} for p,w,k in DR]}
json.dump(out,open('layout.json','w'))
json.dump({"W":W,"L":L,"D":DR},open('local.json','w'))
