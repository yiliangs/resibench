import json,sys
from conv import *
P=dict(yS=9.3,xS=12.9,xW=8.9,xE=17.2,yWt=21.05,yEt=21.35,xN=13.65)
def make(P):
    W=[];Lb=[];Dr=[]
    D=0.25;I=0.1
    def w(p,t=I): W.append({'path':p,'thickness':t})
    def lab(x,y,t,u=None):
        d={'at':[x,y],'type':t}
        if u is not None: d['unit']=u
        Lb.append(d)
    def door(x,y,wd=0.9,k='room'): Dr.append({'at':[x,y],'width':wd,'kind':k})
    yS,xS,xW,xE,yWt,yEt,xN=[P[k] for k in ['yS','xS','xW','xE','yWt','yEt','xN']]
    yC=20.72
    # macro
    w([[1.26,yS],[24.53,yS]],D)
    w([[xS,1.77],[xS,yS]],D)
    w([[xW,yS],[xW,yWt]],D)
    w([[xW,yWt],[1.26,yWt],[1.26,20.7]],D)
    w([[xE,yS],[xE,yEt]],D)
    w([[xE,yEt],[24.54,yEt],[24.54,20.7]],D)
    w([[10.4,yC],[15.4,yC]],D)
    w([[xN,yC],[xN,29.51]],D)
    lab(9.7,15,'corridor')
    # SW unit 4
    u=4
    w([[7.2,1.77],[7.2,yS]]); w([[1.5,4.2],[7.2,4.2]],0)
    w([[7.2,5.6],[xS,5.6]]); w([[10.4,5.6],[10.4,yS]]); w([[10.4,7.8],[xS,7.8]])
    lab(4.5,3,'kitchen',u);lab(4,7,'living',u);lab(10,3.5,'bedroom',u);lab(8.5,7,'corridor',u);lab(11.6,6.7,'bathroom',u);lab(11.6,8.6,'storeroom',u)
    door(9.8,yS,1.0,'entrance');door(7.2,8.0);door(8.8,5.6);door(10.4,6.7,0.8);door(10.4,8.6,0.8)
    # SE unit 5
    u=5
    w([[18.6,1.77],[18.6,yS]]); w([[18.6,4.2],[24.3,4.2]],0)
    w([[xS,5.6],[18.6,5.6]]); w([[15.4,5.6],[15.4,yS]]); w([[xS,7.8],[15.4,7.8]])
    lab(21,3,'kitchen',u);lab(21.5,7,'living',u);lab(15.8,3.5,'bedroom',u);lab(17.2,7,'corridor',u);lab(14.1,6.7,'bathroom',u);lab(14.1,8.6,'storeroom',u)
    door(16.0,yS,1.0,'entrance');door(18.6,8.0);door(17.0,5.6);door(15.4,6.7,0.8);door(15.4,8.6,0.8)
    # W unit 0
    u=0
    w([[5.4,yS],[5.4,12.2]],0); w([[5.4,12.2],[5.4,yWt]])
    w([[1.0,14.77],[5.4,14.77]]); w([[1.26,17.95],[5.4,17.95]])
    w([[5.4,12.2],[xW,12.2]]); w([[6.7,13.6],[6.7,yWt]])
    for yy in (13.6,16.6,18.8): w([[6.7,yy],[xW,yy]])
    lab(3,12,'living',u);lab(7.1,10.8,'kitchen',u);lab(3.2,16.3,'bedroom',u);lab(3.2,19.6,'bedroom',u)
    lab(6.05,16,'corridor',u);lab(7.8,15.1,'bathroom',u);lab(7.8,17.7,'bathroom',u);lab(7.8,20.0,'storeroom',u)
    door(xW,12.9,1.0,'entrance');door(5.4,12.9);door(5.4,16.4);door(5.4,19.6);door(6.7,15.1,0.8);door(6.7,17.7,0.8);door(6.7,20.0,0.8)
    # E unit 2
    u=2
    w([[20.4,yS],[20.4,12.2]],0); w([[20.4,12.2],[20.4,yEt]])
    w([[20.4,14.77],[24.8,14.77]]); w([[20.4,17.95],[24.54,17.95]])
    w([[xE,12.2],[20.4,12.2]]); w([[19.1,13.6],[19.1,yEt]])
    for yy in (13.6,16.6,18.8): w([[xE,yy],[19.1,yy]])
    lab(22.8,12,'living',u);lab(18.7,10.8,'kitchen',u);lab(22.6,16.3,'bedroom',u);lab(22.6,19.6,'bedroom',u)
    lab(19.75,16,'corridor',u);lab(18.0,15.1,'bathroom',u);lab(18.0,17.7,'bathroom',u);lab(18.0,19.9,'storeroom',u)
    door(xE,12.9,1.0,'entrance');door(20.4,12.9);door(20.4,16.4);door(20.4,19.5);door(19.1,15.1,0.8);door(19.1,17.7,0.8);door(19.1,19.9,0.8)
    # NW unit 3
    u=3
    w([[5.2,yWt],[5.2,23.7]],0); w([[5.2,23.7],[5.2,29.51]])
    w([[0.73,25.6],[5.2,25.6]])
    w([[5.2,23.7],[xW,23.7]]); w([[xW,yWt],[xW,23.7]],D); w([[xW,23.7],[10.4,23.7]],D)
    w([[10.4,yC],[10.4,23.7]],D); w([[10.4,23.7],[xN,23.7]])
    w([[6.5,25.0],[xN,25.0]]); w([[6.5,25.0],[6.5,29.51]]); w([[5.2,26.8],[6.5,26.8]])
    w([[10.2,25.0],[10.2,29.51]])
    lab(3,23,'living',u);lab(7,22.4,'kitchen',u);lab(3,27.5,'bedroom',u);lab(8.3,27.2,'bedroom',u);lab(11.8,27.2,'bedroom',u)
    lab(8.0,24.35,'corridor',u);lab(11.9,22.2,'bathroom',u);lab(5.85,28.0,'bathroom',u)
    door(9.65,23.7,1.0,'entrance');door(5.2,24.35);door(5.2,26.2);door(8.3,25.0);door(11.8,25.0);door(11.9,23.7,0.8);door(5.85,26.8,0.8)
    # NE unit 1
    u=1
    w([[15.4,yC],[15.4,23.6]],D); w([[15.4,23.6],[xN,23.6]]); w([[15.4,23.6],[xE,23.6]],D)
    w([[xE,yEt],[xE,23.6]],D); w([[xE,23.6],[21.2,23.6]])
    w([[19.6,yEt],[19.6,23.6]]); w([[21.2,yEt],[21.2,24.9]])
    w([[xN,24.9],[25.08,24.9]])
    w([[17.2,24.9],[17.2,29.51]]); w([[19.6,24.9],[19.6,29.51]],0)
    lab(14.5,22.2,'bathroom',u);lab(19.0,24.25,'corridor',u);lab(18.4,22.4,'bathroom',u);lab(20.4,22.4,'storeroom',u)
    lab(23,23,'bedroom',u);lab(15.3,27.2,'bedroom',u);lab(18.4,27.2,'kitchen',u);lab(22,27.2,'living',u)
    door((15.4+xE)/2,23.6,1.0,'entrance');door(14.5,23.6,0.8);door(18.4,23.6,0.8);door(20.4,23.6,0.8);door(21.2,24.25);door(15.3,24.9);door(18.4,24.9);door(20.4,24.9)
    return {'facade':0.3,'walls':W,'labels':Lb,'doors':Dr}
if __name__=='__main__':
    for a in sys.argv[1:]:
        k,v=a.split('='); P[k]=float(v)
    L=make(P); report(L)
    json.dump(L,open('local.json','w'))
