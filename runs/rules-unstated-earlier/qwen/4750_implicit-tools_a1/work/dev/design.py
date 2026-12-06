import json, math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely import affinity
from geom import DATA, outline, to_local, to_world, R, p0
from model import build, check_connectivity

# design frame: u right, v DOWN (flip local y)
Od = affinity.scale(Polygon(to_local(DATA['outline'])), yfact=-1, origin=(0, 0))
cores_d = [affinity.scale(Polygon(to_local(c['polygon'])), yfact=-1, origin=(0, 0)) for c in DATA['cores']]

P = {}
def setp(**kw): P.update(kw)
setp(v01=4.85, v02=7.5, vhall0=3.7, uLiv0=4.0, uKit0=6.8, uB1=9.9, uB2=13.0, uBath0=16.2,
     uCw=6.0, uCe=12.8, vCs=15.1, uHall1=14.0, vB1a=8.5, vB1b=11.8, uBath1=16.0,
     uHall2=4.8, uHall2e=6.0, vB2a=10.0, vB2b=13.3, vBath2=10.6, vKit2=16.4, u12=8.8)

def layout(P):
    W = []
    def w(path, t): W.append({'path': path, 'thickness': t})
    v01=P['v01']; v02=P['v02']; vh0=P['vhall0']; uL0=P['uLiv0']; uK0=P['uKit0']
    uB1=P['uB1']; uB2=P['uB2']; uBa0=P['uBath0']; uCw=P['uCw']; uCe=P['uCe']; vCs=P['vCs']
    uH1=P['uHall1']; vBa=P['vB1a']; vBb=P['vB1b']; uBa1=P['uBath1']
    uH2=P['uHall2']; uH2e=P['uHall2e']; vB2a=P['vB2a']; vB2b=P['vB2b']; vBa2=P['vBath2']; vK2=P['vKit2']; u12=P['u12']
    # core walls
    w([(6.0,6.58),(8.58,6.58)],0.2)
    w([(6.8,6.58),(6.8,8.37)],0.2)
    w([(6.8,8.37),(8.58,8.37)],0.2)
    w([(8.58,6.58),(8.58,13.37)],0.28)
    w([(8.58,6.58),(11.3,6.58)],0.2)
    w([(11.3,6.58),(11.3,13.37)],0.2)
    w([(6.0,13.37),(11.3,13.37)],0.2)
    # corridor / unit boundaries
    w([(uL0,v01),(uCw,v01)],0.1)
    w([(uCw,v01),(18.33,v01)],0.15)
    w([(uCw,v01),(uCw,6.58)],0.15)
    w([(uCw,13.37),(uCw,vCs)],0.15)
    w([(uCe,v01),(uCe,vCs)],0.15)
    w([(uCw,vCs),(uBa1,vCs)],0.15)
    w([(uBa1-0.05,vCs),(18.33,vCs)],0.0)
    w([(-0.39,v02),(6.8,v02)],0.15)
    w([(u12,vCs),(u12,18.37)],0.15)
    # balcony walls
    w([(-0.39,0.55),(-0.39,6.14)],0.15)
    w([(-0.39,13.66),(-0.39,17.82)],0.15)
    w([(13.47,18.37),(17.8,18.37)],0.15)
    # unit 0
    w([(uL0,0),(uL0,v02)],0.1)
    w([(uL0,vh0),(uK0+0.05,vh0)],0.0)
    w([(uK0,vh0),(18.33,vh0)],0.1)
    w([(uK0,0),(uK0,vh0)],0.1)
    w([(uB1,0),(uB1,vh0)],0.1)
    w([(uB2,0),(uB2,vh0)],0.1)
    w([(uBa0,0),(uBa0,vh0)],0.1)
    # unit 1
    w([(uH1,v01),(uH1,vCs)],0.1)
    w([(uH1,vBa),(18.33,vBa)],0.1)
    w([(uH1,vBb),(18.33,vBb)],0.1)
    w([(uBa1,vBb),(uBa1,vCs)],0.1)
    # unit 2
    w([(uH2,v02),(uH2,18.37)],0.1)
    w([(-0.39,vB2a),(uH2,vB2a)],0.1)
    w([(-0.39,vB2b),(uH2,vB2b)],0.1)
    w([(uH2e,v02),(uH2e,13.37)],0.1)
    w([(uH2e,vBa2),(8.58,vBa2)],0.1)
    w([(uH2,vK2),(u12,vK2)],0.1)
    L = []
    def lab(x,y,t,u=None):
        d={'at':[x,y],'type':t}
        if u is not None: d['unit']=u
        L.append(d)
    lab(1.8,3.0,'living',0); lab(5.4,2.0,'kitchen',0); lab(10.0,4.55,'corridor',0)
    lab(8.3,2.0,'bedroom',0); lab(11.4,2.0,'bedroom',0); lab(14.6,2.0,'bedroom',0)
    lab(17.2,2.0,'bathroom',0); lab(5.0,6.0,'storeroom',0); lab(-1.1,3.0,'balcony',0)
    lab(13.4,9.0,'corridor',1); lab(16.0,6.8,'bedroom',1); lab(16.0,10.1,'bedroom',1)
    lab(15.0,13.2,'bathroom',1); lab(17.0,13.2,'kitchen',1); lab(12.0,16.5,'living',1); lab(15.6,19.0,'balcony',1)
    lab(5.4,12.0,'corridor',2); lab(2.0,8.4,'bedroom',2); lab(2.0,11.4,'bedroom',2)
    lab(2.0,15.5,'living',2); lab(7.3,9.5,'bathroom',2); lab(7.3,12.0,'storeroom',2)
    lab(6.6,17.3,'kitchen',2); lab(-1.1,15.7,'balcony',2)
    lab(9.5,5.85,'corridor')
    D = []
    def door(x,y,wd,k): D.append({'at':[x,y],'width':wd,'kind':k})
    door(9.6,v01,1.0,'entrance'); door(uL0,4.3,0.9,'room')
    door(8.3,vh0,0.8,'room'); door(11.4,vh0,0.8,'room'); door(14.6,vh0,0.8,'room'); door(17.2,vh0,0.8,'room')
    door(5.0,v01,0.7,'room'); door(-0.39,3.0,0.9,'room')
    door(uCe,5.9,1.0,'entrance'); door(uH1,7.0,0.8,'room'); door(uH1,10.0,0.8,'room')
    door(15.0,vCs,0.8,'room'); door(uH1,13.2,0.8,'room'); door(15.6,18.37,0.9,'room')
    door(6.6,vCs,1.0,'entrance'); door(uH2,8.5,0.8,'room'); door(uH2,11.4,0.8,'room')
    door(uH2,13.8,0.9,'room'); door(uH2e,9.5,0.8,'room'); door(uH2e,12.0,0.7,'room')
    door(7.0,vK2,0.8,'room'); door(-0.39,15.7,0.9,'room')
    door(11.3,10.0,1.1,'room')   # corridor -> staircase
    door(7.7,6.58,0.9,'room')    # corridor -> elevator
    return W,L,D

if __name__=='__main__':
    W,L,D = layout(P)
    rep = build(W,L,D,O=Od,core_polys=cores_d)
    probs = check_connectivity(rep)
    print('--- problems ---')
    for p in probs: print(p)
    if not probs: print('none')
