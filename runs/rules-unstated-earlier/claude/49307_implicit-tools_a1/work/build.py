exec(open('/home/agent/work/base.py').read())
from shapely.geometry import MultiPolygon
F=0.3
def ext(p,dvec):
    # ray from p in direction dvec to outline; return point 0.15 before it
    far=(p[0]+dvec[0]*30,p[1]+dvec[1]*30)
    inter=LineString([p,far]).intersection(OL.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    best=min(pts,key=lambda q:Point(p).distance(q))
    return (best.x-dvec[0]*F/2, best.y-dvec[1]*F/2)
S=(0,-1);N=(0,1);W=(-1,0);E=(1,0)
walls=[];labels=[];doors=[]
def wall(path,t): walls.append((path,t))
def lab(p,t,u=None): labels.append((p,t,u))
def door(p,w,k='room'): doors.append((p,w,k))
VL=5.6   # lobby south wall
# ---- west half: unit 0 and unit 2, lobby A
def half(mir, u0, u2):
    m=(lambda U: 41.92-U) if mir else (lambda U:U)
    W_=(E if mir else W); E_=(W if mir else E)
    def P(U,V): return (m(U),V)
    def X(U,V,dv): return ext(P(U,V),(-dv[0],dv[1]) if mir else dv)
    nw=[]
    def w(path,t): wall(path,t)
    # stair side walls / party wall unit0-unit2
    w([X(10.98,3,S),X(10.98,10,N)],0.24)
    w([P(13.84,VL),X(13.84,10,N)],0.24)
    w([P(10.98,VL),P(13.84,VL)],0.2)
    # unit 0
    w([X(3.0,5.5,W),P(10.98,5.5)],0.12)        # south zone / middle
    w([X(2,9.0,W),P(8.3,9.0)],0.12)           # bedrooms bottom
    w([P(3.9,5.5),P(3.9,9.0)],0.12)           # bed3 east
    w([P(5.2,9.0),X(5.2,10,N)],0.12)          # bed1/bed2
    w([P(8.3,5.5),P(8.3,7.6)],0.12); w([P(8.3,9.0),X(8.3,10,N)],0.12)
    w([P(8.3,10.0),P(10.98,10.0)],0.12)       # bath bottom
    w([P(3.9,7.6),P(8.3,7.6)],0.12)           # wc/store top
    w([P(6.3,5.5),P(6.3,7.6)],0.1)            # wc/store split
    w([X(3.9,2,S),P(3.9,3.5),X(2,3.5,W)],0.12)  # loggia
    w([P(7.6,5.5),X(7.6,3,S)],0)              # living/kitchen open
    lab(P(5.5,2.5),'living',u0); lab(P(9.3,3),'kitchen',u0); lab(P(2,2),'balcony',u0)
    lab(P(2.4,7.2),'bedroom',u0); lab(P(3,10.5),'bedroom',u0); lab(P(6.7,11),'bedroom',u0)
    lab(P(9.6,7.5),'corridor',u0); lab(P(9.6,11.5),'bathroom',u0)
    lab(P(5.2,6.5),'bathroom',u0); lab(P(7.3,6.5),'storeroom',u0)
    door(P(10.98,6.7),1.0,'entrance')
    door(P(9.65,5.5),0.9); door(P(3.9,1.9),0.9); door(P(3.9,8.3),0.8); door(P(4.6,9.0),0.8); door(P(7.4,9.0),0.8)
    door(P(9.65,10.0),0.8); door(P(5.25,7.6),0.8); door(P(7.3,7.6),0.8)
    # lobby
    lab(P(12.4,6.7),'corridor')
    # unit 2
    w([P(13.84,VL),P(20.96,VL)],0.12)
    w([P(13.84,9.0),P(20.96,9.0)],0.12)
    w([P(17.2,9.0),X(17.2,10,N)],0.12)
    w([P(15.8,VL),P(15.8,7.6),P(20.96,7.6)],0.12)
    w([P(18.9,VL),P(18.9,7.6)],0.1)
    w([X(13.84,2,S),P(13.84,2.75),P(10.98,2.75)],0.12)  # loggia
    w([P(17.4,VL),X(17.4,3,S)],0)
    lab(P(15.5,2.5),'living',u2); lab(P(19.2,3),'kitchen',u2); lab(P(12.4,2),'balcony',u2)
    lab(P(14.8,7.0),'corridor',u2); lab(P(17.3,6.6),'bathroom',u2); lab(P(19.9,6.6),'storeroom',u2)
    lab(P(15.5,11),'bedroom',u2); lab(P(19,10.5),'bedroom',u2)
    door(P(13.84,6.7),1.0,'entrance')
    door(P(14.8,VL),0.9); door(P(13.84,1.8),0.9); door(P(14.8,9.0),0.8); door(P(18.0,9.0),0.8)
    door(P(17.3,7.6),0.8); door(P(19.9,7.6),0.8)
half(False,0,2); half(True,1,3)
wall([ext((20.96,3),S),ext((20.96,10),N)],0.25)
wall([(20.88,VL),(21.04,VL)],0.12)
