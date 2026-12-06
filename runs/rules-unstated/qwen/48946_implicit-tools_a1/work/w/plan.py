import json, sys
from model import build, report, analyse
from geo import OUT

# design frame: X 0..27.45, Y 0..14.12 ; south facade Y=0, north Y=14.12
P = dict(
    A=4.15, B=23.15, C=15.30, Ys=7.30, Yn=9.73,
    corr0=0.90, corr3=0.90,           # internal leg corridor widths
    u0_b2=3.95, u0_b3=7.65,
    u0_liv=5.55, u0_dk=11.75, u0_b1=9.85,
    u1_row=4.35, u1_p1=7.56, u1_p2=11.16,
    u1_k=7.65, u1_h=9.65, u1_b=11.85,
    u2_row=4.50, u2_p1=19.60, u2_h=18.00, u2_k=20.30, u2_bs=22.10,
    u3_b2=4.10, u3_b3=7.75,
    u3_b1=20.05, u3_k=22.15,
)

def layout(P):
    A=P['A']; B=P['B']; C=P['C']; Ys=P['Ys']; Yn=P['Yn']
    lw0=A-P['corr0']-0.10      # unit0 leg corridor west wall x
    lw3=B+P['corr3']+0.10      # unit3 leg corridor east wall x
    W=[]; L=[]; D=[]
    def w(path,t): W.append((path,t))
    def lab(x,y,t,u=None):
        d={"at":(x,y),"type":t}
        if u is not None: d["unit"]=u
        L.append(d)
    def door(x,y,wd,k): D.append({"at":(x,y),"width":wd,"kind":k})

    # ---- demising / public ----
    w([(A,0.0),(A,Yn)],0.20)                 # unit0 | unit1 + corridor west end
    w([(A,Ys),(13.66,Ys)],0.20)              # corridor south / unit1 north
    w([(0.0,Yn),(12.04,Yn)],0.20)            # corridor north / unit0 wing south (west part)
    w([(12.04,9.73),(13.62,9.73)],0.20)      # landing NW face wall
    w([(C,0.0),(C,5.65)],0.20)               # unit1 | unit2
    w([(B,0.0),(B,7.98)],0.20)               # unit2 | unit3
    w([(B,7.98),(B,9.73)],0.10)              # unit3 band | leg corridor
    w([(17.44,7.98),(B,7.98)],0.20)          # unit2 north / unit3 band south
    # ---- core walls ----
    w([(13.66,5.65),(13.66,7.98)],0.20)
    w([(13.66,5.65),(16.26,5.65)],0.20)
    w([(15.635,5.65),(15.635,8.03)],0.35)
    w([(13.56,8.03),(16.16,8.03)],0.10)
    w([(16.26,P['u2_row']),(16.26,7.98)],0.20)
    w([(16.16,8.00),(17.44,8.00)],0.20)
    w([(17.44,8.00),(17.44,9.73)],0.20)
    w([(16.43,9.73),(17.44,9.73)],0.20)
    w([(16.43,9.73),(16.43,13.83)],0.20)
    w([(13.62,9.73),(13.62,13.83)],0.20)
    w([(13.62,13.83),(16.43,13.83)],0.10)
    # ---- unit 0 ----
    w([(lw0,0.0),(lw0,Yn)],0.10)
    w([(0.0,P['u0_b2']),(lw0,P['u0_b2'])],0.10)
    w([(0.0,P['u0_b3']),(lw0,P['u0_b3'])],0.10)
    w([(P['u0_liv'],Yn-0.13),(P['u0_liv'],14.00)],0.0)
    w([(P['u0_liv']-0.15,P['u0_dk']),(P['u0_b1']+0.10,P['u0_dk'])],0.0)
    w([(P['u0_b1'],Yn),(P['u0_b1'],14.00)],0.10)
    lab((lw0+A)/2,8.9,'corridor',0); lab(1.7,2.2,'bedroom',0); lab(1.7,6.0,'bedroom',0)
    lab(1.7,8.7,'bathroom',0)
    lab(2.5,11.8,'living',0); lab(7.5,10.7,'dining',0); lab(7.5,12.8,'kitchen',0)
    lab(11.7,11.8,'bedroom',0)
    door(A,8.85,0.95,'entrance')
    door(lw0,2.2,0.80,'room'); door(lw0,6.0,0.80,'room'); door(lw0,8.7,0.80,'room')
    door((lw0+A)/2,Yn,0.80,'room')
    door(P['u0_b1'],10.7,0.80,'room')
    # ---- unit 1 ----
    r=P['u1_row']; yn1=(r+Ys-0.10)/2
    w([(A,r),(C,r)],0.10)
    w([(P['u1_p1'],0.0),(P['u1_p1'],r)],0.10)
    w([(P['u1_p2'],0.0),(P['u1_p2'],r)],0.10)
    w([(P['u1_k'],r),(P['u1_k'],Ys)],0.10)
    w([(P['u1_h'],r),(P['u1_h'],Ys)],0.10)
    w([(P['u1_b'],r),(P['u1_b'],Ys)],0.10)
    lab(6.0,2.2,'bedroom',1); lab(9.3,2.2,'living',1); lab(13.0,2.2,'bedroom',1)
    lab(6.0,yn1,'kitchen',1); lab(8.6,yn1,'corridor',1); lab(10.7,yn1,'bathroom',1)
    lab(12.7,yn1,'storeroom',1)
    door(8.6,Ys,0.95,'entrance')
    door(P['u1_k'],yn1,0.80,'room'); door(P['u1_h'],yn1,0.80,'room')
    door(8.6,r,0.90,'room'); door(P['u1_p1'],2.2,0.80,'room'); door(P['u1_p2'],2.2,0.80,'room')
    door(13.0,r,0.80,'room')
    # ---- unit 2 ----
    r2=P['u2_row']; bs=P['u2_bs']
    w([(16.26,r2),(B,r2)],0.10)
    w([(P['u2_p1'],-1.40),(P['u2_p1'],r2)],0.10)
    w([(P['u2_h'],r2),(P['u2_h'],7.98)],0.10)
    w([(P['u2_k'],r2),(P['u2_k'],7.98)],0.10)
    w([(bs,r2),(bs,7.98)],0.10)
    lab(17.0,2.2,'living',2); lab((P['u2_p1']+B)/2,2.2,'bedroom',2)
    lab(17.1,6.3,'corridor',2); lab((P['u2_h']+P['u2_k'])/2,6.3,'kitchen',2)
    lab((P['u2_k']+bs)/2,6.3,'bathroom',2); lab((bs+B)/2,6.3,'storeroom',2)
    door(16.77,8.00,0.90,'entrance')
    door(17.1,r2,0.90,'room'); door(P['u2_h'],6.3,0.80,'room')
    door(P['u2_p1'],2.2,0.80,'room')
    door((P['u2_k']+bs)/2,r2,0.80,'room'); door((bs+B)/2,r2,0.70,'room')
    # ---- unit 3 ----
    w([(lw3,0.0),(lw3,9.73)],0.10)
    w([(lw3,P['u3_b2']),(27.45,P['u3_b2'])],0.10)
    w([(lw3,P['u3_b3']),(27.45,P['u3_b3'])],0.10)
    w([(17.44,9.73),(27.45,9.73)],0.20)
    w([(P['u3_b1'],9.73),(P['u3_b1'],14.00)],0.10)
    w([(P['u3_k'],9.60),(P['u3_k'],14.00)],0.0)
    lab(20.0,8.85,'corridor',3); lab((B+lw3)/2,5.0,'corridor',3)
    lab((lw3+27.15)/2,2.2,'bedroom',3); lab((lw3+27.15)/2,6.0,'bedroom',3); lab((lw3+27.15)/2,8.7,'bathroom',3)
    lab(18.2,11.8,'bedroom',3); lab(21.1,11.8,'kitchen',3); lab(24.8,11.8,'living',3)
    door(17.44,8.85,0.95,'entrance')
    door(18.7,9.73,0.80,'room'); door(21.0,9.73,0.80,'room'); door(22.6,9.73,0.90,'room')
    door(B,8.85,0.80,'room')
    door(lw3,2.2,0.80,'room'); door(lw3,6.0,0.80,'room'); door(lw3,8.7,0.80,'room')
    # ---- public ----
    lab(8.0,(Ys+0.10+min(Yn,9.63))/2,'corridor')
    return W,L,D

def make(P):
    W,L,D = layout(P)
    return build(W,L,D)

def areas(P):
    a = analyse(make(P))
    return [a['unit_areas'].get(u,0) for u in range(4)], a

if __name__=='__main__':
    js = make(P)
    a = report(js)
    json.dump(js, open('/home/agent/work/layout.json','w'), indent=1)
    for l,i,ar in a['res']:
        print('   %-10s u%s %6.2f' % (l['type'], l.get('unit','-'), ar))
