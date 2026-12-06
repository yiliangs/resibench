import json,math
from inp import D
ang=math.atan2(-31.64,28.11); c,s=math.cos(ang),math.sin(ang)
def G(p): u,v=p; return [round(u*c-v*s,2), round(u*s+v*c,2)]
uG=-23.55; vS=21.15; vTm=32.55; vTe=33.8
P=dict(xcol=-20.3, v_lb=25.2, v_bb=29.4, v_kh=27.4, v_hb=30.9,  # unit0
       v_land=27.3, v_l1=25.0, x_k=-14.2, x_b3=-12.5, x_bath=-11.0, v_ne=28.4, x_nb=-12.18, Z=-9.3,  # unit1
       x_h=-5.28, x_b2=-5.58, v2=25.6, v_kb=28.3, v_hb2=29.5)
def build(P,Pe=None):
  Pe=Pe or P
  W=[];L=[];Dr=[]
  def half(f,u0,u1,u2,stub,ring,vstub,p):
    w=lambda path,t: W.append(([(f(x),y) for x,y in path],t))
    l=lambda pt,ty,un=None: L.append(((f(pt[0]),pt[1]),ty,un))
    d=lambda pt,wd,k='room': Dr.append(((f(pt[0]),pt[1]),wd,k))
    # unit P0
    w([(-17.72,vS),(-17.72,vTe)],0.25)
    w([(uG,p['v_lb']),(p['xcol'],p['v_lb'])],0.1)
    w([(p['xcol'],p['v_lb']),(-17.72,p['v_lb'])],0)
    w([(p['xcol'],p['v_lb']),(p['xcol'],vTe)],0.1)
    w([(uG,p['v_bb']),(p['xcol'],p['v_bb'])],0.1)
    w([(p['xcol'],p['v_kh']),(-17.72,p['v_kh'])],0)
    w([(p['xcol'],p['v_hb']),(-17.72,p['v_hb'])],0.1)
    xc=p['xcol']
    l(((uG+(-17.72))/2,(21.3+p['v_lb'])/2),'living',u0)
    l(((uG+xc)/2,(p['v_lb']+p['v_bb'])/2),'bedroom',u0)
    l(((uG+xc)/2,(p['v_bb']+33.6)/2),'bedroom',u0)
    l(((xc-17.72)/2,(p['v_lb']+p['v_kh'])/2),'kitchen',u0)
    l(((xc-17.72)/2,(p['v_kh']+p['v_hb'])/2),'corridor',u0)
    l(((xc-17.72)/2,(p['v_hb']+33.6)/2),'bathroom',u0)
    d((xc,(p['v_kh']+p['v_bb'])/2),0.8); d((xc,(p['v_bb']+p['v_hb'])/2),0.8)
    d(((xc-17.72)/2,p['v_hb']),0.7)
    d((-17.72,28.15),0.9,'entrance')
    # landing
    w([(-17.72,p['v_land']),(-15.06,p['v_land'])],0.2)
    W.append(stub); W.append(ring)
    w([(-15.06,p['v_land']),(-15.06,vTe)],0.25)
    l((-16.0,28.7),'corridor')
    # unit P1
    vl=p['v_l1'];xk=p['x_k'];xb3=p['x_b3'];xba=p['x_bath'];vne=p['v_ne'];xnb=p['x_nb'];Z=p['Z']
    w([(-17.72,vl),(xk,vl)],0)
    w([(xk,vl),(Z,vl)],0.1)
    w([(xb3,vS),(xb3,vl)],0.1)
    w([(xk,vl),(xk,p['v_land'])],0.1)
    w([(-15.06,p['v_land']),(xk,p['v_land'])],0.1)
    w([(xba,vl),(xba,vne)],0.1)
    w([(-15.06,vne),(Z,vne)],0.1)
    w([(xnb,vne),(xnb,vTm)],0.1)
    w([(Z,vS),(Z,vTm)],p.get('tdem',0.25))
    l(((-17.72+xb3)/2,(21.3+vl)/2),'living',u1)
    l(((xb3+Z)/2,(21.3+vl)/2),'bedroom',u1)
    l(((-17.72+xk)/2,(vl+p['v_land'])/2),'kitchen',u1)
    l(((xk+xba)/2,(vl+vne)/2),'corridor',u1)
    l(((xba+Z)/2,(vl+vne)/2),'bathroom',u1)
    l(((-15.06+xnb)/2,(vne+32.35)/2),'bedroom',u1)
    l(((xnb+Z)/2,(vne+32.35)/2),'bedroom',u1)
    d((-15.06,(p['v_land']+vne)/2),0.85,'entrance')
    d(((xk+xb3)/2,vl),0.9); d(((xb3+xba)/2,vl),0.8); d((xba,(vl+vne)/2),0.7)
    d(((-15.06+xnb)/2,vne),0.8); d(((xnb+xba)/2,vne),0.75); d((xk,(vl+p['v_land'])/2),0.8)
    # unit P2
    xh=p['x_h'];xb2=p['x_b2'];v2=p['v2'];vkb=p['v_kb'];vhb=p['v_hb2']
    w([(-3.79,v2),(-3.79,27.9)],0.1)
    w([(-3.79,27.9),(-3.79,vTm)],0.25)
    w([(xh,v2),(xh,vTm)],0.1)
    w([(xb2,v2),(-2.49,v2)],0.1)
    w([(Z,v2),(xb2,v2)],0)
    w([(xb2,vS),(xb2,v2)],0.1)
    w([(Z,vkb),(xh,vkb)],0.1)
    w([(xh,vhb),(-3.79,vhb)],0.1)
    l(((Z+xb2)/2,(21.3+v2)/2),'living',u2)
    l(((Z+xh)/2,(v2+vkb)/2),'kitchen',u2)
    l(((xb2-2.49)/2,(21.3+v2)/2),'bedroom',u2)
    l(((xh-3.79)/2,(v2+vhb)/2),'corridor',u2)
    l(((-3.79-2.49)/2,(v2+27.72)/2),'storeroom',u2)
    l(((xh-3.79)/2,(vhb+32.35)/2),'bathroom',u2)
    l(((Z+xh)/2,(vkb+32.35)/2),'bedroom',u2)
    d((-3.79,28.6),0.9,'entrance')
    d((xh,(v2+vkb)/2),0.8); d((xh,(vkb+vhb)/2),0.8); d(((xh-3.79)/2,vhb),0.7)
    d(((xh-3.79)/2,v2),0.8); d((-3.79,(v2+27.72)/2),0.7)
  idw=lambda x:x
  half(idw,0,1,2,([(-17.72,29.17),(-16.43,29.17)],0.36),
       ([(-16.35,27.97),(-15.76,27.97),(-15.76,28.24),(-16.35,28.24),(-16.35,27.97)],0.1),29.17,P)
  # east mirror
  K=[(-23.55,18.55),(-17.72,12.78),(-15.06,10.08),(-3.79,-1.19),(-2.49,-2.49)]
  def fe(x):
    for (a,A),(b,B) in zip(K,K[1:]):
      if a-1e-9<=x<=b+1e-9: return round(A+(x-a)*(B-A)/(b-a),3)
    raise ValueError(x)
  n0=len(W)
  half(fe,4,5,3,([(12.78,29.14),(11.42,29.14)],0.36),
       ([(10.83,27.96),(11.39,27.96),(11.39,28.23),(10.83,28.23),(10.83,27.96)],0.1),29.14,Pe)
  # remove the stub/ring that were mirrored? they are appended raw - ok. fix landing label east
  W.append(([(-3.79,27.9),(-1.19,27.9)],0.36))
  W.append(([(-2.49,vS),(-2.49,27.9)],P.get('tdem',0.25)))
  return W,L,Dr
def to_json(W,L,Dr,fac=0.3):
  out={"facade":fac,"walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in W],
       "labels":[dict(at=G(p),type=ty,**({} if un is None else {"unit":un})) for p,ty,un in L],
       "doors":[{"at":G(p),"width":w,"kind":k} for p,w,k in Dr]}
  return out
if __name__=='__main__':
  import sys
  Pw=dict(P,Z=-9.33,tdem=0.2); Pe=dict(P,Z=-9.5,tdem=0.2,x_nb=-12.22,x_bath=-10.9)
  W,L,Dr=build(Pw,Pe)
  json.dump(to_json(W,L,Dr,0.28),open('layout.json','w'))
  print(len(W),len(L),len(Dr))
