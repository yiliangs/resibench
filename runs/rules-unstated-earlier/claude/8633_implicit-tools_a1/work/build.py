import json, math, zlib, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity
from data import D
ANG=math.atan2(-10.67,58.49)
c,s=math.cos(-ANG),math.sin(-ANG)
def toL(p): return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)
def toG(p):
    C,S=math.cos(ANG),math.sin(ANG)
    return (round(p[0]*C-p[1]*S,2), round(p[0]*S+p[1]*C,2))
F=0.3
OL=Polygon([toL(p) for p in D['outline']])
def ray(p,d):
    # intersect ray from p in direction d with outline boundary, return nearest point, back off F/2
    far=(p[0]+d[0]*50,p[1]+d[1]*50)
    inter=OL.exterior.intersection(LineString([p,far]))
    pts=[g for g in getattr(inter,'geoms',[inter])]
    best=min(pts,key=lambda q:Point(p).distance(q))
    return (best.x-d[0]*F/2, best.y-d[1]*F/2)
def S(u): return ray((u,15.5),(0,-1))
def N(u): return ray((u,15.5),(0,1))
def W(v): return ray((5,v),(-1,0))
def E(v): return ray((50,v),(1,0))

walls=[]; labels=[]; doors=[]
def w(pts,t): walls.append((pts,t))
def lab(p,t,u=None): labels.append((p,t,u))
def door(p,wd,k='room'): doors.append((p,wd,k))
T=0.25; P=0.12
# ---- demising / core walls
w([S(8.5),(8.5,14.95)],T); w([(7.52,14.95),N(7.52)],T)
w([S(11.96),N(11.96)],T)
w([S(17.66),N(17.66)],T)
w([S(25.57),N(25.57)],T)
w([S(30.05),N(30.05)],T)
AX=36.845
w([S(AX),N(AX)],T)
w([S(43.65),N(43.65)],T)
w([S(47.2),(47.2,14.97)],T); w([(48.15,14.97),N(48.15)],T)
w([(7.52,14.95),(11.96,14.95)],T)
w([(25.57,15.0),(30.04,15.0)],T)
w([(43.65,14.97),(48.15,14.97)],T)
# corridors / loggias
lab((9.7,19.0),'corridor'); lab((27.8,19.0),'corridor'); lab((45.9,19.0),'corridor')
lab((10.2,12.9),'balcony',0)
lab((27.8,12.9),'balcony',3); lab((45.4,12.9),'balcony',5)
door((7.52,18.96),1.0,'entrance'); door((11.96,18.96),1.0,'entrance')
door((25.57,18.96),1.0,'entrance'); door((30.05,18.96),1.0,'entrance')
door((43.65,18.96),1.0,'entrance'); door((48.15,18.96),1.0,'entrance')

# ---- unit 1 (west) and unit 5 (mirror)
def unit_end(m, unit, x0):
    # m(u) maps unit-1 local u to actual
    M=lambda u: m(u)
    w([W(15.45) if m(0)<10 else E(15.45),(M(7.52),15.45)],P) if False else None
    side = W if m(0)<10 else E
    w([side(15.45),(M(4.56),15.45)],P)
    w([(M(4.56),15.45),(M(7.52),15.45)],0)
    w([S(M(4.56)),(M(4.56),15.45)],0)
    w([side(19.03),(M(3.0),19.03)],P)
    w([(M(3.0),15.45),N(M(3.0))],P)
    w([(M(4.56),15.45),(M(4.56),18.26)],P)
    w([(M(4.56),19.78),N(M(4.56))],P)
    w([(M(4.56),18.26),(M(7.52),18.26)],P)
    w([(M(4.56),19.78),(M(7.52),19.78)],P)
    lab((M(1.5),13.0),'living',unit); lab((M(6.0),13.0),'kitchen',unit)
    lab((M(0.7),17.2),'bedroom',unit); lab((M(0.7),21.0),'bedroom',unit)
    lab((M(3.8),17.0),'corridor',unit); lab((M(6.0),16.8),'bathroom',unit)
    lab((M(6.0),20.3),'storeroom',unit)
    door((M(3.0),18.4),0.8); door((M(3.0),19.7),0.8); door((M(4.56),17.0),0.8)
    door((M(6.0),19.78),0.8); door((M(3.78),15.45),0.9)
unit_end(lambda u:u,1,0)
unit_end(lambda u:55.67-u,5,0)
door((47.2,13.0),0.9)

# ---- unit 0
w([(11.96,15.56),(15.64,15.56)],P); w([(15.64,15.56),(17.66,15.56)],0)
w([(13.46,15.56),N(13.46)],P); w([(15.64,15.56),N(15.64)],P)
w([(13.46,18.2),(15.64,18.2)],P)
lab((14.8,13.0),'living',0); lab((12.75,17.5),'corridor',0); lab((14.5,16.9),'bathroom',0)
lab((14.5,18.9),'storeroom',0); lab((16.6,17.5),'kitchen',0)
door((12.75,15.56),0.8); door((13.46,16.9),0.8); door((13.46,18.9),0.7); door((11.96,13.0),0.9)
# ---- unit 3
w([(17.66,15.26),(25.57,15.26)],P); w([S(23.0),(23.0,15.26)],0)
w([(21.26,15.26),N(21.26)],P); w([(22.66,15.26),(22.66,17.84)],P); w([(22.66,17.84),(25.57,17.84)],P)
lab((20.0,13.0),'living',3); lab((24.2,13.0),'kitchen',3); lab((19.5,17.5),'bedroom',3)
lab((23.5,18.8),'corridor',3); lab((24.0,16.5),'bathroom',3)
door((21.26,18.8),0.8); door((24.0,17.84),0.8); door((21.96,15.26),0.9); door((25.57,13.0),0.9)
# ---- unit 2 and 4 (mirror)
def mid(m,unit):
    w([S(m(32.36)),(m(32.36),15.3)],P)
    w([(m(30.04),15.3),(m(34.1),15.3)],P); w([(m(34.1),15.3),(m(AX),15.3)],0)
    w([(m(31.56),16.76),N(m(31.56))],P); w([(m(31.56),16.76),(m(34.1),16.76)],P)
    w([(m(34.1),15.3),N(m(34.1))],P)
    lab((m(31.2),13.0),'balcony',unit); lab((m(34.5),13.0),'living',unit)
    lab((m(30.8),18.0),'corridor',unit); lab((m(32.8),18.2),'bathroom',unit)
    lab((m(35.4),17.5),'kitchen',unit)
    door((m(32.8),16.76),0.8); door((m(33.2),15.3),0.9); door((m(32.36),13.0),0.9)
mid(lambda u:u,2); mid(lambda u:2*AX-u,4)
