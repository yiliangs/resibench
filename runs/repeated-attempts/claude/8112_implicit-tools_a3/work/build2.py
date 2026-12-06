import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from geo import O, C, toL, toG
from render import render

F=0.4; D=0.3; I=0.1
OL=Polygon([toL(p) for p in O])
CL=[Polygon([toL(p) for p in c]) for c in C]
N=(0,1); S=(0,-1); E=(1,0); W=(-1,0)
def ray(p, d):
    L=LineString([p,(p[0]+d[0]*30,p[1]+d[1]*30)])
    inter=L.intersection(OL.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    best=min(pts,key=lambda q:Point(p).distance(q))
    return (best.x-d[0]*F/2, best.y-d[1]*F/2)
UA=[(6.14,42.43),(13.68,34.99),(13.83,34.84),(16.06,32.56),(16.21,32.405),(24.36,24.36)]
def umap(u):
    xs=[a for a,b in UA]; ys=[b for a,b in UA]
    if u<=xs[0]: return ys[0]-(u-xs[0])
    return float(np.interp(u,xs,ys))
def vmap(v): return float(np.interp(v,[-12,-6.96,-1.82,12],[-12,-6.93,-1.75,12]))

walls=[]; labels=[]; doors=[]
def cluster(m, P, U):
    def mdir(d):
        a=m((0,0)); b=m(d); return (round(b[0]-a[0]),round(b[1]-a[1]))
    def mw(pts,t):
        out=[]
        for p in pts:
            if p[0]=='F': out.append(ray(m((p[1],p[2])), mdir(p[3])))
            else: out.append(m(p))
        walls.append({'path':out,'t':t})
    def lab(p,typ,unit): labels.append({'at':m(p),'type':typ,'unit':unit})
    def door(p,w,kind='room'): doors.append({'at':m(p),'w':w,'kind':kind})
    s=P['s']; Lt=P['L']; X1=P['X1']
    uw=13.68; ue=16.21; b=24.36; Ds=0.32
    h=D/2
    # demising
    mw([('F',uw,-5,S),(uw,Lt)],Ds)
    mw([('F',ue,-5,S),(ue,Lt)],Ds)
    mw([('F',8,s,W),(uw,s)],D)
    mw([(uw,Lt),(X1,Lt),('F',X1,0,N)],D)
    lab(((uw+ue)/2,(-1.82+Lt)/2),'corridor',None)
    # ---- SW
    u=U['SW']; y1=P['sw_y1']; k=P['sw_k']; bx=P['sw_b']; by=P['sw_bath_y']; bx2=P['sw_bath_x']
    mw([('F',8,y1,W),(uw,y1)],I)
    mw([('F',k,-5,S),(k,y1)],0)
    mw([(bx,y1),(bx,s)],I)
    mw([(bx,by),(bx2,by),(bx2,s)],I)
    lab((8,-6),'living',u); lab(((k+uw)/2,-5.5),'kitchen',u)
    lab((8,(y1+s)/2),'bedroom',u); lab(((bx+bx2)/2,(by+s)/2),'bathroom',u)
    lab(((bx2+uw)/2,(y1+s)/2),'corridor',u)
    door((uw,(-1.82+s-h)/2),1.0,'entrance')
    door((bx,(y1+by)/2),0.8)
    door(((bx2+bx)/2,by),0.8)
    door(((bx+k)/2,y1),0.9)
    # ---- NW
    u=U['NW']; lx=P['nw_lx']; ky=P['nw_ky']; bx=P['nw_bx']; hx=P['nw_hx']; kx=P['nw_kx']
    mw([(lx,s),(lx,ky)],I)
    mw([(lx,ky),('F',lx,3,N)],0)
    mw([(lx,ky),(kx,ky)],I)
    mw([(kx,s),('F',kx,ky,N)],I)
    mw([(hx,Lt),('F',hx,0,N)],I)
    lab((8,2),'living',u); lab(((lx+kx)/2,(ky+2.6)/2),'kitchen',u)
    lab(((lx+kx)/2,(s+ky)/2),'bathroom',u); lab(((kx+hx)/2,1.0),'corridor',u)
    lab(((hx+X1)/2,1.0),'bedroom',u)
    door(((uw+ue)/2,Lt),1.0,'entrance')
    door((kx,(s+ky)/2+0.1),0.8)
    door((kx,(ky+2.68)/2),0.9)
    door((hx,0.6),0.8)
    # ---- E (mid)
    u=U['E']; y1=P['e_y1']; y2=P['e_y2']; bx=P['e_bx']; hx=P['e_hx']; cy=P['e_cy']; ky=P['e_ky']
    xe=X1+h  # west face of north block part
    mw([(ue,y1),(P['e_bx3'],y1)],I); mw([(P['e_bx3'],y1),(b,y1)],0)
    mw([(bx,-5),(bx,y1)],I) ; walls[-1]['path'][0]=ray(m((bx,-5)),mdir(S))
    mw([(hx,y1),(hx,cy)],I)
    mw([(hx,cy),(P['e_bx3'],cy),(P['e_bx3'],y1)],I)
    mw([(P['e_bx3'],cy),(P['e_bx3'],Lt)],0)
    mw([(P['e_bx3'],ky),(b,ky)],0)
    mw([(X1,P['e_ly']),(b,P['e_ly'])],I)
    # remove: living/dining boundary zero
    mw([(bx,y1),(b,y1)],0) if False else None
    lab((17.5,-5),'bedroom',u); lab(((bx+b)/2,-5),'living',u)
    lab(((ue+hx)/2,(y1+cy)/2),'corridor',u)
    lab(((hx+P['e_bx3'])/2,(y1+cy)/2),'bathroom',u)
    lab(((X1+b)/2,(y1+ky)/2),'dining',u)
    lab(((X1+b)/2,(ky+P['e_ly'])/2),'kitchen',u)
    lab(((X1+b)/2,(P['e_ly']+4.2)/2),'balcony',u)
    door((ue,(-1.82+Lt-h)/2),1.0,'entrance')
    door(((ue+hx)/2,y1),0.8)
    door(((hx+P['e_bx3'])/2,cy),0.8)
    door(((X1+b)/2,P['e_ly']),0.9)

def make(P,P2=None):
    walls.clear(); labels.clear(); doors.clear()
    idm=lambda p:(p[0],p[1]); c2=lambda p:(umap(p[0]),vmap(p[1]))
    cluster(idm,P,{'SW':1,'NW':0,'E':2})
    cluster(c2,P2 or P,{'SW':5,'NW':3,'E':4})
    walls.append({'path':[ray((24.36,0),S),ray((24.36,0),N)],'t':D})

def evaluate(verbose=True):
    inner=OL.buffer(-F,join_style=2)
    ws=[LineString(w['path']).buffer(w['t']/2,cap_style=3,join_style=2) for w in walls if w['t']>0]
    wu=unary_union(ws)
    free=inner.difference(wu).difference(unary_union(CL))
    geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    for w in walls:
        if w['t']!=0: continue
        z=LineString(w['path']); ng=[]
        for g in geoms:
            ng+= list(split(g,z).geoms) if g.intersects(z) else [g]
        geoms=ng
    used={}
    for L in labels:
        p=Point(L['at']); hit=[i for i,g in enumerate(geoms) if g.contains(p)]
        if not hit: print('LABEL MISS',L); continue
        if hit[0] in used: print('DUP',L)
        used[hit[0]]=L; L['area']=geoms[hit[0]].area; L['poly']=geoms[hit[0]]
    units={}
    for L in labels:
        if 'area' in L: units.setdefault(L['unit'],[]).append((L['type'],round(L['area'],1)))
    if verbose:
        for k in sorted(units,key=lambda x:(x is None,x if x is not None else 0)):
            print(k, round(sum(a for t,a in units[k] if t!='balcony'),1), units[k])
        for i,g in enumerate(geoms):
            if i not in used and g.area>0.01: print('unlabeled',round(g.area,2),g.representative_point())
    return inner,wu,geoms,units

def draw(fn='plan.png'):
    inner,wu,geoms,units=evaluate(False)
    cols={'living':(250,220,150),'kitchen':(250,170,120),'bedroom':(170,210,250),'bathroom':(150,240,240),'corridor':(220,220,220),'storeroom':(200,180,230),'dining':(240,200,200),'balcony':(180,240,170)}
    layers=[(OL,(80,80,80)),(inner,(255,255,255))]
    for L in labels:
        if 'poly' in L:
            c=cols[L['type']]
            if L['unit'] is None: c=(255,255,100)
            layers.append((L['poly'],c))
    for c in CL: layers.append((c,(120,60,60)))
    layers.append((wu,(0,0,0)))
    for d in doors: layers.append((Point(d['at']).buffer(d['w']/2),(255,0,0) if d['kind']=='room' else (0,160,0)))
    for L in labels: layers.append((Point(L['at']).buffer(0.08),(0,0,255)))
    render(fn,layers,(5.5,-9,43,6),40)

P=dict(s=-0.55,L=-0.3,X1=21.6, sw_y1=-4.2, sw_k=11.5, sw_b=9.9, sw_bath_y=-2.8, sw_bath_x=12.1,
       nw_lx=10.8, nw_ky=1.45, nw_bx=13.05, nw_kx=13.6, nw_hx=16.2,
       e_y1=-3.7, e_bx=19.9, e_hx=18.05, e_cy=-1.7, e_ky=-0.9, e_ly=1.6, e_bx3=20.45, e_y2=None)
if __name__=='__main__':
    make(P); evaluate(); draw()
