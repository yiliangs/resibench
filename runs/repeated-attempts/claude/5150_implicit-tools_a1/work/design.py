import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
D=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
a=math.atan2(24.04-16.94,26.9-16.72)
def toL(p):
    c,s=math.cos(-a),math.sin(-a); return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)
def toG(p):
    c,s=math.cos(a),math.sin(a); return (round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2))
F=0.3
OL=Polygon([toL(p) for p in D['outline']])
inner=OL.buffer(-F,join_style=2)
mid=OL.buffer(-F/2,join_style=2).exterior
def snap(p,q):
    """extend/trim end q of segment p->q along direction so it hits facade mid line"""
    dx,dy=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
    far=(p[0]+ux*60,p[1]+uy*60)
    inter=LineString([(p[0]-ux*60,p[1]-uy*60),far]).intersection(mid)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    best=min(pts,key=lambda r: r.distance(Point(q)))
    return (best.x,best.y)
W=[]  # (path, t, snapstart, snapend)
def w(path,t=0.12,s0=False,s1=False): W.append((path,t,s0,s1))
U=0.25
# --- public / demising
w([(11,6.2),(23.6,6.2)],U,True,True)
w([(16.9,-2.1),(16.9,6.2)],U)
w([(16.9,-2.1),(23.47,-2.1)],U)
w([(23.47,-8),(23.47,-0.42),(23.42,4.2)],U,True,True)
w([(20.08,4.055),(23.4,4.055)],0.23)
# --- unit 2 (west)
w([(16.9,-2.1),(16.9,-4.0)],0.12)
w([(16.9,-4.0),(16.9,-7.5)],0,False,True)
w([(14.0,-4.0),(16.9,-4.0)],0.12,True,False)
w([(14.9,-4.0),(14.9,6.2)],0.12)
w([(14,0.4),(14.9,0.4)],0.12,True,False)
w([(14,2.6),(14.9,2.6)],0.12,True,False)
w([(14.9,3.8),(16.9,3.8)],0.12)
w([(20.3,-2.1),(20.3,-7.5)],0.2,False,True)
w([(11.3,1.64),(11.8,1.64),(11.8,2.38),(11.3,2.38)],0.12)
# --- unit 1 (north)
w([(15.0,6.2),(15.0,12.0)],0.12)
w([(13,8.4),(15.0,8.4)],0.12,True,False)
w([(15.0,8.2),(17.3,8.2)],0.12)
w([(17.3,8.2),(17.3,10.6)],0.12)
w([(15.0,10.6),(17.3,10.6)],0.12)
w([(13,12.0),(19.6,12.0)],0.12,True,False)
w([(16.0,12.0),(16.0,15)],0.12,False,True)
w([(19.6,6.2),(19.6,15)],0.12,False,True)
w([(19.6,12.8),(24,12.8)],0.2,False,True)
w([(19.6,8.8),(24,8.8)],0,False,True)
# --- unit 0 (east)
w([(23.47,0.0),(34,0.0)],0.12,False,True)
w([(27.3,0),(27.3,3)],0.12,False,True)
w([(31.3,0),(31.3,3)],0.12,False,True)
w([(25.4,-1.4),(32.4,-1.4)],0.12)
w([(25.4,-3.6),(25.4,-1.4)],0.12)
w([(27.9,-3.6),(27.9,-1.4)],0.12)
w([(30.3,-3.6),(30.3,-1.4)],0.12)
w([(32.4,-3.6),(32.4,0)],0.12)
w([(23.47,-3.6),(34,-3.6)],0.12,False,True)
w([(27.0,-3.6),(27.0,-7)],0,False,True)
w([(33.5,-3.6),(33.5,-7)],0.2,False,True)
w([(28.51,-2.14),(29.04,-2.14),(29.04,-1.84),(28.51,-1.84),(28.51,-2.14)],0.12)

LB=[]
def lab(x,y,t,u=None): LB.append(((x,y),t,u))
lab(18,2,'corridor'); 
# u2
lab(13.5,-6,'kitchen',2); lab(19,-5,'living',2); lab(22,-5,'balcony',2)
lab(13,-2,'bedroom',2); lab(13,1.2,'bathroom',2); lab(13,4.3,'bedroom',2)
lab(15.8,0,'corridor',2); lab(15.8,5,'storeroom',2)
# u1
lab(13.3,10.2,'bedroom',1); lab(16.1,9.4,'bathroom',1); lab(13.3,7.3,'bathroom',1)
lab(18.4,8,'corridor',1); lab(13.5,14,'bedroom',1); lab(17.6,14,'bedroom',1)
lab(22,7.5,'kitchen',1); lab(22,10.8,'living',1); lab(22,14.5,'balcony',1)
# u0
lab(25.4,2,'bedroom',0); lab(29.3,2,'bedroom',0); lab(33.4,2,'bedroom',0)
lab(34,-1.8,'bedroom',0); lab(24.4,-2,'corridor',0); 
lab(26.6,-2.5,'bathroom',0); lab(29.1,-2.8,'bathroom',0); lab(31.3,-2.5,'storeroom',0)
lab(25.2,-5.8,'kitchen',0); lab(30,-5.8,'living',0); lab(34.5,-5.8,'balcony',0)
DO=[]
def door(x,y,wd=0.8,k='room'): DO.append(((x,y),wd,k))
door(16.9,-1.0,1.0,'entrance'); door(18.0,6.2,1.0,'entrance'); door(23.47,-1.2,1.0,'entrance')
# u2
door(15.85,-4.0,0.9); door(16.9,-3.0,0.9); door(20.3,-4.5,0.9)
door(14.9,-1.5); door(14.9,1.5); door(14.9,3.2); door(15.85,3.8)
# u1
door(15.0,11.3); door(16.15,10.6); door(15.0,7.3); door(15.5,12.0); door(17.9,12.0)
door(19.6,10.0,0.9); door(22.3,12.8,0.9)
# u0
door(24.5,0); door(29.0,0); door(31.8,0); door(32.4,-0.7)
door(26.6,-1.4); door(29.6,-1.4); door(31.35,-1.4); door(24.5,-3.6,0.9); door(33.5,-5.5,0.9)
