import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from geo import O, C, toL, toG
from render import render

F=0.35; D=0.25; I=0.1
OL=Polygon([toL(p) for p in O])
CL=[Polygon([toL(p) for p in c]) for c in C]

def ray(p, d):
    # point where ray from p in direction d meets outline, then back off F/2
    L=LineString([p,(p[0]+d[0]*30,p[1]+d[1]*30)])
    inter=L.intersection(OL.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    best=min(pts,key=lambda q:Point(p).distance(q))
    return (best.x-d[0]*F/2, best.y-d[1]*F/2)
N=(0,1); S=(0,-1); E=(1,0); W=(-1,0)
def fs(u,v,d): return ray((u,v),d)

# u-map cluster1 -> cluster2 (piecewise linear), v-map
UA=[(0,48.57-0+0.0),(6.14,42.43),(13.83,34.84),(16.07,32.55),(24.36,24.36)]
def umap(u):
    xs=[a for a,b in UA]; ys=[b for a,b in UA]
    if u<=xs[1]: return ys[1]-(u-xs[1])
    return float(np.interp(u,xs,ys))
def vmap(v):
    return float(np.interp(v,[-12,-6.96,-1.82,12],[-12,-6.93,-1.75,12]))

walls=[]; labels=[]; doors=[]
def wall(path,t): walls.append({'path':[tuple(p) for p in path],'t':t})
def lab(p,typ,unit=None): labels.append({'at':tuple(p),'type':typ,'unit':unit})
def door(p,w,kind='room'): doors.append({'at':tuple(p),'w':w,'kind':kind})

def cluster(m, P, units):
    """m: mapping fn (u,v)->(u,v); P params; units: dict role->unit index"""
    def M(p): return m(p)
    def W_(path,t):
        wall([M(p) for p in path],t)
    def mdir(d):
        a=M((0,0)); b=M(d); return (round(b[0]-a[0]),round(b[1]-a[1]))
    def FW(u,v,d):  # facade point from mapped interior point
        q=M((u,v)); return q, ray(q, mdir(d))
    s=P['s']; Lt=P['L']; X1=P['X1']
    uw=13.705; ue=16.195
    # --- demising walls
    # stair west wall + landing west wall
    def mw(pts,t):  # pts: list of mapped points or ('F',u,v,dir)
        out=[]
        for p in pts:
            if p[0]=='F':
                q=M((p[1],p[2])); out.append(ray(q, mdir(p[3])))
            else: out.append(M(p))
        wall(out,t)
    mw([('F',uw,-5,S),(uw,Lt)],D)
    mw([('F',ue,-5,S),(ue,Lt)],D)
    mw([('F',8,s,W),(uw,s)],D)
    mw([(uw,Lt),(X1,Lt),('F',X1,0,N)],D)
    # ---- SW unit
    u=units['SW']
    mw([('F',8,P['sw_y1'],W),(uw,P['sw_y1'])],I)          # living/bed split
    mw([('F',P['sw_k'],-5,S),(P['sw_k'],P['sw_y1'])],0)    # living | kitchen open
    mw([(P['sw_b'],P['sw_y1']),(P['sw_b'],s)],I)          # bedroom east wall
    mw([(P['sw_b'],P['sw_bath_y']),(P['sw_bath_x'],P['sw_bath_y']),(P['sw_bath_x'],s)],I)
    lab(M((8,-6)),'living',u); lab(M((12.5,-5.5)),'kitchen',u)
    lab(M((8,-2)),'bedroom',u); lab(M(((P['sw_b']+P['sw_bath_x'])/2,(P['sw_bath_y']+s)/2)),'bathroom',u)
    lab(M((12.6,-3)),'corridor',u)
    door(M((uw,(-1.82+s-D/2)/2)),0.9,'entrance')
    door(M((P['sw_b'],(P['sw_y1']+P['sw_bath_y'])/2)),0.8)
    door(M(((P['sw_bath_x']+P['sw_b'])/2,P['sw_bath_y'])),0.8)
    door(M((11.0,P['sw_y1'])),0.9)
    # ---- NW unit
    u=units['NW']
    lx=P['nw_lx']; ky=P['nw_ky']; bx=P['nw_bx']; hx=P['nw_hx']
    mw([(lx,s),(lx,ky)],I)              # living | bath
    mw([(lx,ky),('F',lx,3,N)],0)        # living | kitchen open
    mw([(lx,ky),(bx,ky),(bx,s)],I)      # bath top / east
    mw([(bx,ky),(uw,ky),('F',uw,ky,N)],I)   # kitchen/hall top... kitchen east wall
    mw([(hx,Lt),('F',hx,0,N)],I)        # hall | bedroom
    lab(M((8,2)),'living',u); lab(M(((lx+uw)/2,(ky+2.6)/2)),'kitchen',u)
    lab(M(((lx+bx)/2,(s+ky)/2)),'bathroom',u); lab(M(((uw+hx)/2,1.0)),'corridor',u)
    lab(M(((hx+X1)/2,1.0)),'bedroom',u)
    door(M(((uw+ue)/2,Lt)),0.9,'entrance')
    door(M((bx,(s+ky)/2)),0.8)
    door(M((uw,(ky+2.6)/2)),0.8)
    door(M((hx,1.0)),0.8)
    # ---- E unit (mid)
    u=units['E']
    b=24.36
    ey=P['e_y']; ek=P['e_k']; ebx=P['e_bx']; eby=P['e_by']
    mw([(ue,ey),(b,ey)],I)                     # living top
    mw([('F',ek,-5,S),(ek,ey)],0)              # kitchen | living
    mw([(ebx,ey),(ebx,Lt)],I)                  # hall | bedroom zone
    mw([(ue,eby),(ebx,eby)],I)                 # bath / hall
    by2=P['e_bedy']
    mw([(ebx,by2),(b,by2)],I) if by2 is not None else None
    lab(M((21,-5)),'living',u); lab(M(((ue+ek)/2,-5)),'kitchen',u)
    lab(M(((ue+ebx)/2,(eby+ey)/2)),'bathroom',u); lab(M(((ue+ebx)/2,(eby+Lt)/2)),'corridor',u)
    lab(M((22.8,3.5)),'bedroom',u)
    if by2 is not None: lab(M((22.8,(ey+by2)/2)),P['e_low'],u)
    door(M((ue,(-1.82+Lt-D/2)/2)),0.9,'entrance')
    door(M(((ue+ebx)/2,eby)),0.8)
    door(M((ebx,(ey+eby)/2 if False else (Lt+eby)/2)),0.8)
    door(M(((ebx+ue)/2+0.3,ey)),0.9) if False else None

P=dict(s=-0.7,L=-0.3,X1=20.6, sw_y1=-4.2, sw_k=11.5, sw_b=9.9, sw_bath_y=-3.0, sw_bath_x=12.1,
       nw_lx=10.8, nw_ky=1.45, nw_bx=13.05, nw_hx=16.2,
       e_y=-3.3, e_k=18.6, e_bx=18.6, e_by=-1.4, e_bedy=-1.0, e_low='storeroom')
idm=lambda p:(p[0],p[1])
c2=lambda p:(umap(p[0]),vmap(p[1]))
cluster(idm,P,{'SW':1,'NW':0,'E':2})
cluster(c2,P,{'SW':5,'NW':3,'E':4})
wall([ray((24.36,0),S),ray((24.36,0),N)],D)

# ---------- evaluate
def build_geom():
    inner=OL.buffer(-F,join_style=2)
    ws=[LineString(w['path']).buffer(w['t']/2,cap_style=3,join_style=2) for w in walls if w['t']>0]
    zs=[LineString(w['path']) for w in walls if w['t']==0]
    wu=unary_union(ws) if ws else Polygon()
    free=inner.difference(wu).difference(unary_union(CL))
    # split by zero walls
    from shapely.ops import split
    geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    for z in zs:
        ng=[]
        for g in geoms:
            if g.intersects(z):
                ng+=list(split(g,z.buffer(0.001).exterior) .geoms) if False else list(split(g,z).geoms)
            else: ng.append(g)
        geoms=ng
    return inner,wu,geoms
inner,wu,spaces=build_geom()
res={}
used=set()
for L in labels:
    p=Point(L['at']); hit=[i for i,g in enumerate(spaces) if g.contains(p)]
    if not hit: print('LABEL MISS',L); continue
    i=hit[0]
    if i in used: print('DUP',L)
    used.add(i)
    L['area']=spaces[i].area; L['poly']=spaces[i]
units={}
for L in labels:
    if 'area' in L:
        units.setdefault(L['unit'],[]).append((L['type'],round(L['area'],1)))
for k in sorted(units,key=lambda x:(x is None,x)):
    print(k, round(sum(a for t,a in units[k]),1), units[k])
for i,g in enumerate(spaces):
    if i not in used and g.area>0.05: print('unlabeled',round(g.area,2),g.representative_point())
if __name__=='__main__':
    cols={'living':(250,220,150),'kitchen':(250,170,120),'bedroom':(170,210,250),'bathroom':(150,240,240),'corridor':(220,220,220),'storeroom':(200,180,230),'dining':(240,200,200),'balcony':(180,240,170)}
    layers=[(OL,(80,80,80)),(inner,(255,255,255))]
    for L in labels:
        if 'poly' in L:
            c=cols[L['type']]
            if L['unit'] is None: c=(255,255,140)
            layers.append((L['poly'],c))
    for c in CL: layers.append((c,(120,60,60)))
    layers.append((wu,(0,0,0)))
    for d in doors:
        layers.append((Point(d['at']).buffer(0.2),(255,0,0)))
    render('plan.png',layers,(5.5,-9,43,6),40)
