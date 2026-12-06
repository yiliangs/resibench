import json, math
from geo import *
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

FAC=0.35
TD=0.3   # demising / core
TP=0.1    # partition

def half(p, M):
    """p: core params in mirrored-local coords. M: function local(u,v)->local."""
    W=[];Lb=[];D=[]
    def w(path,t): W.append(([M(*q) for q in path],t))
    def lab(u,v,typ,unit=None): Lb.append((M(u,v),typ,unit))
    def door(u,v,wd,kind='room'): D.append((M(u,v),wd,kind))
    s0=p['s0']; gc=p['gc']; gw=p['gw']; lf=p['lf']; sS=p['sS']; lS=p['lS']; cN=p['cN']
    uA=p['uA']; uC=p['uC']; uB=p['uB']
    xW=s0-TD/2            # core west wall centre
    yS=sS-TD/2            # stair south wall
    yN=cN+TD/2            # core north wall
    xL=lf+TD/2            # lift east wall
    yL=4.4                # lobby south wall
    PW=17.72
    # demising / core walls
    w([[0.1,yL],[xL,yL]],TD)
    w([[xW,yL],[xW,yN]],TD)
    w([[xW,yS],[gc,yS]],TD)
    w([[gc,yS],[gc,yN]],gw)
    w([[gc,lS-0.07],[xL,lS-0.07]],0.14)
    w([[xW,yN],[xL,yN]],TD)
    w([[xL,yL],[xL,10.5]],TD)
    w([[uA,10.5],[uA,14.75]],TD)
    w([[uB,p['uBend']],[uB,yL]],TD)
    # lobby
    lab((xW+gc)/2,(yL+yS)/2,'corridor')
    door(gc-0.66,yS,1.0,'room')       # stair
    door((gc+xL)/2,lS-0.07,0.9,'room')   # lift
    # ---- unit B (south row)
    b=p['B']
    w([[3.6,0.15],[3.6,yL]],TP)
    w([[3.6,2.4],[5.9,2.4]],TP)
    w([[5.9,p['b59']],[5.9,2.4]],TP)
    w([[5.9,2.4],[7.85,2.4]],0)
    w([[7.85,p['b785']],[7.85,yL]],0)
    lab(1.9,2.3,'bedroom',b); lab(4.7,1.3,'bathroom',b); lab(5.0,3.4,'corridor',b)
    lab(6.9,0.8,'kitchen',b); lab(9.7,1.8,'living',b)
    door(6.75,yL,1.0,'entrance'); door(3.6,3.45,0.8); door(4.75,2.4,0.8)
    # ---- unit A (west + north-west)
    a=p['A']
    w([[4.15,yL],[4.15,10.5]],TP)
    w([[0.15,7.8],[4.15,7.8]],TP)
    w([[1.8,7.8],[1.8,10.5]],TP)
    w([[0.1,10.5],[uA,10.5]],TP)
    w([[7.9,yN],[7.9,10.5]],TP)
    w([[6.8,10.5],[6.8,p['a68']]],TP)
    w([[2.9,10.5],[2.9,13.25]],0)
    w([[0.1,13.25],[2.9,13.25]],0)
    lab(2.2,6.1,'bedroom',a); lab(3.0,9.1,'bathroom',a); lab(1.0,9.1,'storeroom',a)
    lab(4.9,7.0,'corridor',a); lab((7.95+uA)/2,9.9,'storeroom',a)
    lab(1.5,11.8,'kitchen',a); lab(4.5,13.5,'living',a); lab((6.8+uA)/2,13.0,'bedroom',a)
    door(xW,5.26,1.0,'entrance'); door(4.15,6.6,0.8); door(4.15,9.1,0.8)
    door(1.05,10.5,0.7); door(4.9,10.5,0.9); door(7.35,10.5,0.8); door(7.9,9.9,0.7)
    # ---- unit C (east)
    c=p['C']
    hx=14.5
    w([[12.37,yL],[14.0,yL]],TP)
    w([[13.9,yL],[PW,yL]],0)
    w([[hx,yL],[hx,10.5]],TP)
    w([[hx,7.4],[PW,7.4]],TP)
    w([[16.6,7.4],[16.6,10.5]],TP)
    w([[uA,10.5],[PW,10.5]],TP)
    w([[13.55,10.5],[13.55,14.75]],TP)
    lab(14.8,2.2,'living',c); lab(13.5,7.0,'corridor',c); lab(16.0,5.9,'kitchen',c)
    lab(15.6,8.9,'bathroom',c); lab(17.15,8.9,'storeroom',c)
    lab((uA+13.55)/2,12.6,'bedroom',c); lab(15.6,12.6,'bedroom',c)
    door(xL,5.26,1.0,'entrance'); door(13.2,yL,0.9); door(hx,6.0,0.8); door(hx,8.9,0.8)
    door(17.15,10.5,0.7); door(14.05,10.5,0.8); door(13.0,10.5,0.8)
    return W,Lb,D

ident=lambda u,v:(u,v)
mir=lambda u,v:(round(35.44-u,2),v)
pl=dict(s0=5.89,gc=10.86,gw=0.2,lf=12.23,sS=6.26,lS=7.65,cN=9.03,uA=10.3,uC=10.3,uB=11.7,uBend=-0.75,b59=-0.3,b785=-1.1,a68=15.9,A=0,C=1,B=4)
pr=dict(s0=35.44-29.55,gc=round(35.44-24.55,2),gw=0.2,lf=round(35.44-23.17,2),sS=6.28,lS=7.66,cN=9.03,uA=10.3,uC=10.3,uB=11.7,uBend=-0.75,b59=-0.3,b785=-1.1,a68=15.9,A=2,C=3,B=5)
def build(pl,pr):
    W1,L1,D1=half(pl,ident)
    W2,L2,D2=half(pr,mir)
    W=W1+W2+[([(17.72,0.15),(17.72,14.75)],0.25)]
    return W,L1+L2,D1+D2
