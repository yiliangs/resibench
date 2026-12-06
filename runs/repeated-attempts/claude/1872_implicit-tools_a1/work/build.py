import json,sys
from frame import *
P=dict(A=14.54,B=27.78,split0=7.6,split1=21.17,split2=34.76,lb=6.3,dA=0,dB=0,ht=7.65,c0=3.3,c0b=2.1)
for kv in sys.argv[1:]:
    k,v=kv.split('='); P[k]=float(v)
A=P['A'];B=P['B'];S0=P['split0'];S1=P['split1'];S2=P['split2']
walls=[];labels=[];doors=[]
def W(pts,th): walls.append((pts,th))
def Lb(p,t,u=None): labels.append((p,t,u))
def D(p,w,k='room'): doors.append((p,w,k))
LB=P['lb'];HT=P['ht'];TN=11.5; TNe=12.78; TS=0.15
D2=0.2; P1_=0.1
# ---- cores / landings
# NW
W([(5.97,12.8),(5.97,LB),(8.54,LB),(8.54,12.1)],D2)
W([(S0,TS),(S0,LB)],D2)
# mid
W([(19.91,TN),(19.91,7.06),(19.83,7.06),(19.83,5.4),(22.51,5.4),(22.51,7.06),(22.42,7.06),(22.42,TN)],D2)
W([(S1,TS),(S1,5.4)],D2)
# SE
W([(33.78,TN),(33.78,LB),(36.39,LB),(36.39,TNe)],D2)
W([(S2,TS),(S2,LB)],D2)
# demising
W([(A,TN),(A,3.4),(A-P['dA'],3.4),(A-P['dA'],TS)],D2)
W([(B,TN),(B,3.4),(B+P['dB'],3.4),(B+P['dB'],TS)],D2)
Lb((7.2,7.6),'corridor'); Lb((21.2,6.2),'corridor'); Lb((34.0,7.6),'corridor')
def mir(s,x0,sg): return x0+sg*s
# ---- end unit (4.5) template: x from landing wall, sg direction; xc=col1, xb=col2
def endunit(u,x0,sg,sp,xface,tn):
    X=lambda x: round(x0+sg*x,3)
    c1=P['c0']; c2=P['c0']+1.2
    # x positions: c1 = 2.67 from wall ...
    c1=x0-sg*0  # placeholder
    a=2.67; b=3.87
    W([(X(a),TS),(X(a),4.3)],P1_)            # bed3|living
    W([(X(xface),4.3),(X(a),4.3)],P1_)        # bed3|stem/bath
    W([(X(a),4.3),(x0,4.3)],0)               # living|kitchen
    W([(x0,4.3),(x0,LB)],0)                 # kitchen|living ext
    W([(X(a),4.3),(X(a),LB)],P1_)           # stem|kitchen
    W([(X(a),LB),(x0,LB)],P1_)             # kitchen|hall
    W([(X(b),4.3),(X(b),HT)],P1_)          # bath|stem
    W([(X(xface),HT),(x0,HT)],P1_)        # beds|hall
    W([(X(a),HT),(X(a),tn)],P1_)           # bed1|bed2
    Lb((X((a+xface)/2),2.2),'bedroom',u)
    Lb((X(a/2)-sg*0.3 if False else (X(a)+sp)/2,2.2),'living',u)
    Lb((X(a/2),5.3),'kitchen',u)
    Lb((X((a+b)/2),5.3),'corridor',u)
    Lb((X((b+xface)/2),6.0),'bathroom',u)
    Lb((X(a/2),10.2),'bedroom',u)
    Lb((X((a+xface)/2),10.2),'bedroom',u)
    D((x0,round((LB+HT)/2+0.05,2)),0.9,'entrance')
    D((X(a/2),HT),0.8); D((X((a+b)/2),HT),0.8)
    D((X(b),5.6),0.8); D((X((a+b)/2),4.3),0.8); D((X(a/2),LB),0.8)
# P0: x0=5.97, toward -s, facade face at s=0.3 -> x=5.67+; use xface=5.82 (s=0.15)
endunit(1,5.97,-1,S0,5.82,12.8)
endunit(5,36.39,+1,S2,42.17-36.39,12.75)
# ---- template A (P1,P4): x0 at core wall, sg dir, far wall xf (centre), sp under-landing split
def tA(u,x0,sg,xf,sp):
    X=lambda x: round(x0+sg*x,3)
    Wd=abs(xf-x0); hb=Wd-2.0; bs=Wd/2
    W([(X(hb),4.5),(xf,4.5)],P1_)
    W([(x0,4.5),(X(hb),4.5)],0)
    W([(x0,4.5),(x0,LB)],0)
    W([(x0,LB),(X(hb),LB)],P1_)
    W([(X(hb),4.5),(X(hb),HT)],P1_)
    W([(x0,HT),(xf,HT)],P1_)
    W([(X(bs),HT),(X(bs),TN)],P1_)
    Lb(((sp+xf)/2,2.2),'living',u)
    Lb((X(hb/2),5.4),'kitchen',u)
    Lb((X(hb/2),(LB+HT)/2),'corridor',u)
    Lb((X((hb+Wd)/2),6.0),'bathroom',u)
    Lb((X(bs/2),9.6),'bedroom',u); Lb((X((bs+Wd)/2),9.6),'bedroom',u)
    D((x0,round((LB+HT)/2+0.05,2)),0.9,'entrance')
    D((X(bs/2),HT),0.8); D((X((bs+hb)/2),HT),0.8)
    D((X(hb),round((LB+HT)/2,2)),0.8); D((X(hb/2),LB),0.8)
tA(0,8.54,+1,A,S0)
tA(3,33.78,-1,B,S2)
# ---- template C (P2,P3): mid core
def tC(u,x0,sg,xf,sp):
    X=lambda x: round(x0+sg*x,3)
    Wd=abs(xf-x0); bs=2.75; ks=2.83
    W([(xf,6.85),(x0,6.85)],P1_)
    W([(X(bs),6.85),(X(bs),TN)],P1_)
    W([(xf,5.4),(x0,5.4)],P1_)
    W([(X(ks),3.4),(X(ks),5.4)],P1_)
    W([(xf,3.4),(X(ks),3.4)],P1_)
    W([(X(ks),3.4),(sp,3.4)],0)
    Lb(((sp+xf)/2,1.8),'living',u)
    Lb(((X(ks)+sp)/2,4.4),'kitchen',u)
    Lb((X((ks+Wd)/2),4.4),'bathroom',u)
    Lb((X(Wd/2),6.12),'corridor',u)
    Lb((X(bs/2),9.2),'bedroom',u); Lb((X((bs+Wd)/2),9.2),'bedroom',u)
    D((x0,6.15),0.9,'entrance')
    D((X(bs/2),6.85),0.8); D((X((bs+Wd)/2+0.3*0),6.85),0.8)
    D((X(1.4),5.4),0.8); D((X((ks+Wd)/2),5.4),0.8)
tC(2,19.83,-1,A,S1)
tC(4,22.51,+1,B,S1)
out={"facade":0.3,
 "walls":[{"path":[list(tg(p)) for p in pts],"thickness":th} for pts,th in walls],
 "labels":[dict({"at":list(tg(p)),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in labels],
 "doors":[{"at":list(tg(p)),"width":w,"kind":k} for p,w,k in doors]}
def r2(o):
    if isinstance(o,float): return round(o,2)
    if isinstance(o,list): return [r2(x) for x in o]
    if isinstance(o,dict): return {k:r2(v) for k,v in o.items()}
    return o
json.dump(r2(out),open('layout.json','w'))
