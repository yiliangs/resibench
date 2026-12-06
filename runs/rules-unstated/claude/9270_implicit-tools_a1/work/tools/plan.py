import sys; sys.path.insert(0,'/home/agent/work/tools'); sys.path.insert(0,'/home/agent/work')
from build import *
from shapely.geometry import Polygon, LineString
O=Polygon([fw(p) for p in outline]); FC=O.exterior
def F(x,y,d):
    # extend from (x,y) in direction d until outline, then step back to the band middle
    dx,dy={'N':(0,1),'S':(0,-1),'E':(1,0),'W':(-1,0)}[d]
    L=LineString([(x,y),(x+dx*30,y+dy*30)])
    I=L.intersection(FC)
    pts=[I] if I.geom_type=='Point' else list(I.geoms)
    p=min(pts,key=lambda q:(q.x-x)**2+(q.y-y)**2)
    return [round(p.x-dx*FAC/2,2), round(p.y-dy*FAC/2,2)]
P=dict(X0=14.54,XA=12.6,XS=18.2,XE=19.95,X3=21.7,YL=5.7,YN=2.7,YS=0.3,YF=1.9,
       YA=6.8,YB=3.4,YBA=7.9,X1H=17.0,Y1=-1.5,X1B=16.4,YAN=4.3,
       X2H=22.1,X2K=24.4,Y2=-1.9,Y2H=-1.5,Y3=4.0,X3B=24.4,Y3B=2.4,Y3K=6.6)
def spec(P):
    g=P.get
    X0,XA,XS,XE,X3=g('X0'),g('XA'),g('XS'),g('XE'),g('X3')
    YL,YN,YS,YF=g('YL'),g('YN'),g('YS'),g('YF')
    W=[]
    def w(path,t): W.append({'path':path,'t':t})
    # demising / public
    w([F(X0,8,'N'),F(X0,0,'S')],0.27)
    w([F(X3,8,'N'),[X3,g('Y3')]],0.27)
    w([[X3,g('Y3B')],[X3,YS]],0.25)
    w([[X0,YL],[XS,YL]],0.25); w([[XE,YL],[X3,YL]],0.25)
    w([[XS,YL],[XS,YS]],0.25)
    w([[XE,YL],[XE,YF]],0.25); w([[XE,YS],F(XE,YS,'S')],0.25)
    w([[XE,YF],[X3,YF]],0.25)
    w([[X0,YS],[XS,YS]],0.15); w([[XS,YS],F(XS,YS,'E')],0.25)
    w([[X0,YN],[XS,YN]],0.25)
    # core fillers
    w([[15.0,10.5],[X3,10.5]],0.2); w([[15.9,7.77],[15.9,10.5]],0.26); w([[19.5,9.33],[X3,9.33]],0.26)
    # unit 0
    XA,YA,YB,YBA=g('XA'),g('YA'),g('YB'),g('YBA')
    w([F(XA,YA,'W'),[XA,YA]],0.15)
    w([[XA,YS],F(XA,YA,'N')],0.12)
    w([[XA,YBA],[X0,YBA]],0.12)
    w([F(XA,YB,'W'),[XA,YB]],0.12)
    w([F(XA,YS,'W'),[XA,YS]],0.0); w([[XA,YS],[X0,YS]],0.12)
    w([[X0,g('YAN')],[XS,g('YAN')]],0.12)
    # unit 1
    X1H,Y1,X1B=g('X1H'),g('Y1'),g('X1B')
    w([[X1H,Y1],[X1H,YS]],0.12)
    w([[X0,Y1],[X1H,Y1]],0.0); w([[X1H,Y1],[XE,Y1]],0.12)
    w([[X1B,YS],[X1B,YN]],0.12)
    # unit 2
    X2H,X2K,Y2,Y2H=g('X2H'),g('X2K'),g('Y2'),g('Y2H')
    w([[XE,Y2H],[X2H,Y2H]],0.12)
    w([[X2H,YS],[X2H,Y2],[X2K,Y2],[X2K,YS]],0.12)
    w([[X2K,Y2],F(X2K,Y2,'E')],0.0)
    # unit 3
    Y3,X3B,Y3B,Y3K=g('Y3'),g('X3B'),g('Y3B'),g('Y3K')
    w([[X3,Y3],F(X3,Y3,'E')],0.12)
    w([[X3B,YS],[X3B,Y3]],0.12)
    w([[X3,Y3B],[X3B,Y3B]],0.12)
    w([[X3B,Y3],[X3B,Y3K]],0.0); w([[X3B,Y3K],F(X3B,Y3K,'E')],0.0)
    Lb=[]
    def l(x,y,t,u=None):
        d={'at':[x,y],'type':t}
        if u is not None: d['unit']=u
        Lb.append(d)
    l(18.9,6.6,'corridor')
    l(11,9,'bedroom',0); l(13.6,9.2,'bathroom',0); l(11,5.2,'bedroom',0); l(13.6,4,'corridor',0)
    l(10.8,1.9,'kitchen',0); l(11.5,-3,'living',0); l(16.3,3.5,'bathroom',0); l(16.3,5.0,'storeroom',0)
    l(17,-3.5,'living',1); l(15.7,-0.6,'kitchen',1); l(18.5,-0.6,'corridor',1); l(17.3,1.5,'bathroom',1); l(15.4,1.5,'storeroom',1)
    l(23.5,-3.5,'living',2); l(21,-0.6,'corridor',2); l(23.2,-0.8,'bathroom',2); l(26,-0.8,'kitchen',2)
    l(24.5,8.5,'living',3); l(26,5.3,'kitchen',3); l(26,2,'bedroom',3); l(23,1.3,'bathroom',3); l(20.8,3.2,'corridor',3)
    D=[]
    def d(x,y,wd,k='room'): D.append({'at':[x,y],'w':wd,'k':k})
    d(X0,6.35,1.0,'entrance'); d(19.07,YS,1.0,'entrance'); d(20.85,YS,1.0,'entrance'); d(20.85,YL,1.0,'entrance')
    d(XA,7.35,0.8); d((XA+X0)/2,YBA,0.8); d(XA,5.2,0.8); d((XA+X0)/2,YS,0.9); d(XA,1.9,0.8); d(X0,3.5,0.8); d(X0,5.0,0.8)
    d(17.6,YS,0.8); d(15.5,YS,0.8); d(18.5,Y1,0.8)
    d(21.0,Y2H,0.8); d(X2H,-0.6,0.8)
    d(23.0,Y3,0.9); d(23.0,Y3B,0.8); d(X3B,3.2,0.8)
    return {'walls':W,'labels':Lb,'doors':D}
if __name__=='__main__':
    S=spec(P); run(S); export(S,'/home/agent/work/layout.json')
