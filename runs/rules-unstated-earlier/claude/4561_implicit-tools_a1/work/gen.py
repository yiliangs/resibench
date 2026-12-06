import json, math
from geo import *
AX=29.08
T=0.3; t=0.12
P=dict(d_e=9.25, x_n=10.3)
def half(side, P):
    """side 'L' or 'R'; returns walls, labels, doors in mirrored-local coords and unit ids"""
    W=[];L=[];D=[]
    U0,U1,U2 = (0,1,2) if side=='L' else (5,3,4)
    xe=P['d_e']; xn=P['x_n']
    def w(path,th=t): W.append((path,th))
    def lab(at,ty,u=None): L.append((at,ty,u))
    def door(at,wd,k='room'): D.append((at,wd,k))
    # demising / core walls
    w([(-3.6,5.8),(10.89,5.8)],T)          # wall S
    w([(10.89,5.8),(14.54,5.8)],t)         # unit2 internal hall/living
    w([(0.0,5.8),(0.0,7.42),(3.56,7.42)],T) # corridor west+north
    w([(3.56,7.3),(3.56,9.68)],T)          # stair west
    w([(3.56,9.53),(10.89,9.53),(10.89,5.8)],T) # stair top + landing east
    w([(10.89,9.53),(14.54,9.53)],T)       # unit2 hall/bedroom
    w([(xe,0.2),(xe,5.8)],T)               # unit0/unit2
    w([(xn,9.53),(xn,13.75)],T)            # unit1/unit2
    # unit 0
    w([(-3.6,3.95),(3.76,3.95)])
    w([(0.2,0.2),(0.2,3.95)])
    w([(3.76,0.2),(3.76,5.8)])
    w([(-0.9,3.95),(-0.9,5.8)])
    w([(3.76,4.13),(7.6,4.13),(7.6,5.8)],0)
    lab((-1.7,2.0),'bedroom',U0); lab((2.0,2.0),'bedroom',U0)
    lab((-2.2,4.8),'bathroom',U0); lab((1.5,4.8),'corridor',U0)
    lab((5.0,5.2),'kitchen',U0); lab((6.0,2.0),'living',U0)
    door((2.5,5.8),1.0,'entrance'); door((-0.3,3.95),0.8); door((2.0,3.95),0.8)
    door((-0.9,4.8),0.8); door((3.76,4.85),0.9)
    if side=='R':
        w([(5.42,4.13),(7.17,4.13),(7.17,4.45),(5.42,4.45),(5.42,4.13)],0.1)
    # unit 1
    w([(-3.6,9.5),(0.0,9.5)])
    w([(0.0,7.42),(0.0,13.75)])
    w([(1.36,7.42),(1.36,10.7),(0.0,10.7)])
    w([(1.36,9.66),(3.56,9.66)])
    w([(7.4,9.53),(7.4,13.75)],0)
    lab((-1.7,7.7),'bedroom',U1); lab((-1.7,11.5),'bedroom',U1)
    lab((0.7,9.0),'corridor',U1); lab((2.4,8.6),'bathroom',U1)
    lab((4.5,11.6),'living',U1); lab((8.8,11.6),'kitchen',U1)
    door((0.72,7.42),1.0,'entrance'); door((0.0,8.3),0.8); door((0.0,10.1),0.8)
    door((1.36,8.6),0.8); door((1.36,10.2),0.8)
    # unit 2
    w([(12.46,5.8),(12.46,9.53)])
    w([(12.46,8.36),(14.54,8.36)])
    w([(14.54,3.3),(12.4,3.3),(12.4,5.8)],0)
    lab((11.7,2.0),'living',U2); lab((13.4,4.5),'kitchen',U2)
    lab((11.7,7.5),'corridor',U2); lab((13.4,7.0),'bathroom',U2)
    lab((13.4,8.9),'storeroom',U2); lab((12.4,11.6),'bedroom',U2)
    door((10.89,7.4),1.0,'entrance'); door((11.6,5.8),0.9); door((12.46,7.0),0.8)
    door((12.46,8.9),0.7); door((11.7,9.53),0.8)
    lab((5.0,6.6),'corridor',None)
    return W,L,D
def build(P):
    walls=[];labels=[];doors=[]
    walls.append({"path":[list(tog((14.54,0.2))),list(tog((14.54,13.75)))],"thickness":T})
    for side in 'LR':
        W,L,D=half(side,P)
        m=(lambda p:p) if side=='L' else (lambda p:(AX-p[0],p[1]))
        for path,th in W: walls.append({"path":[list(tog(m(p))) for p in path],"thickness":th})
        for at,ty,u in L:
            d={"at":list(tog(m(at))),"type":ty}
            if u is not None: d["unit"]=u
            labels.append(d)
        for at,wd,k in D: doors.append({"at":list(tog(m(at))),"width":wd,"kind":k})
    return {"facade":0.4,"walls":walls,"labels":labels,"doors":doors}
if __name__=='__main__':
    lay=build(P)
    json.dump(lay,open('layout.json','w'))
