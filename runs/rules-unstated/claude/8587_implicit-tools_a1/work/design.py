import json, sys, math
from geo import *
from shapely.geometry import box
F=0.34
def ny(x):  # north outline y at x
    l=LineString([(x,-1),(x,20)]).intersection(OUT.exterior)
    ys=[p.y for p in getattr(l,'geoms',[l])]
    return max(ys)
def sy(x):
    l=LineString([(x,-1),(x,20)]).intersection(OUT.exterior)
    ys=[p.y for p in getattr(l,'geoms',[l])]
    return min(ys)
NE=lambda x: ny(x)-F/2     # wall end in north facade band
SE=lambda x: sy(x)+F/2
W=[];L=[];D=[]
def wall(pts,t): W.append(([list(p) for p in pts],t))
def lab(x,y,typ,u=None): L.append(((x,y),typ,u))
def door(x,y,w,kind='room'): D.append(((x,y),w,kind))
TC=0.25; TD=0.3; TP=0.12; CL=0.01
LS=4.1   # landing south wall
PN=9.2   # passage north wall
PASS=1.15
cores={1:dict(s=(6.828,7.523,9.627,12.545),l=(7.613,5.984,8.869,7.304),side='E'),
       2:dict(s=(23.041,7.5,25.805,12.583),l=(23.824,6.03,25.048,7.308),side='WE',pe=1.4),
       3:dict(s=(39.22,7.509,42.045,12.555),l=(40.04,5.972,41.327,7.291),side='WE',pw=1.4)}
P=dict(B1=15.95, B2=None, e1=0,e2=0,e3=0,e4=0)
for k in ['e1','e2','e3','e4']: pass
args=dict(a.split('=') for a in sys.argv[1:]) if len(sys.argv)>1 else {}
for k,v in args.items(): P[k]=float(v)
info={}
for i,cd in cores.items():
    sx0,sy0,sx1,sy1=cd['s']; lx0,ly0,lx1,ly1=cd['l']
    SW=sx0-TC/2-CL; SEX=sx1+TC/2+CL
    ym=(ly1+sy0)/2; tg=sy0-ly1-2*CL
    PW=SW-TC/2-cd.get('pw',PASS)-TC/2 if 'W' in cd['side'] else SW
    PE=SEX+TC/2+cd.get('pe',PASS)+TC/2
    info[i]=dict(SW=SW,SE=SEX,PW=PW,PE=PE,ym=ym)
    # stair side walls
    if i==1:
        wall([(SW,SE(SW)),(SW,NE(SW)-0.0)],TC)   # full height: unit0 east wall
    else:
        wall([(SW,ym),(SW,NE(SW))],TC)
    wall([(SEX,ym),(SEX,NE(SEX))],TC)
    wall([(SW,ym),(SEX,ym)],tg)
    # lift ring
    a=lx0-0.1-CL; b=lx1+0.1+CL; c0=ly0-0.1-CL
    wall([(a,ym),(a,c0),(b,c0),(b,ym)],0.2)
    door((lx0+lx1)/2,c0,0.9)
    # stair doors
    door(SEX,8.35,0.9)
    if 'W' in cd['side']: door(SW,8.35,0.9)
    # landing south wall
    wall([(PW,LS),(PE,LS)],TC)
    # passage north walls
    wall([(SEX,PN),(PE,PN)],TC)
    if 'W' in cd['side']: wall([(PW,PN),(SW,PN)],TC)
    lab((SEX+PE)/2, 5.0,'corridor')
    # chunk divider
    mid=(PW+PE)/2 if i>1 else 8.93
    info[i]['mid']=mid
    wall([(mid,SE(mid)),(mid,LS)],TC)
# ---------- P-type units
def ex(y):
    l=LineString([(30,y),(60,y)]).intersection(OUT.exterior)
    return max(p.x for p in getattr(l,'geoms',[l]))-F/2
def punit(u,xa,xb,dirn,pw_x,niche_x,e,chunk_mid,ntop_fn,bw=2.6,store=True,east=False):
    """xa..xb inner faces, passage wall centre pw_x, passage on side dirn (+1: passage at xa)"""
    w=xb-xa
    X=(lambda q: xa+q) if dirn==1 else (lambda q: xb-q)
    far=X(w)  # far inner face
    farc=far+ (0) 
    # passage wall: from south (or LS if e>0) to PN
    y0=LS if e>0 else SE(pw_x)
    wall([(pw_x,y0),(pw_x,PN)],TC)
    if e>0:
        wall([(pw_x,LS),(X(e),LS),(X(e),SE(X(e)))],TC)
    YK=5.4; YH=7.6
    # kitchen/living zero line
    FX=(lambda y: ex(y)) if east else (lambda y: X(w)+dirn*0.1)
    wall([(X(0)-dirn*0.1,YK),(FX(YK),YK)],0)
    wall([(X(0)-dirn*0.1,YH),(FX(YH),YH)],TP)
    # north band separation (hall | bedroom/bath)
    wall([(pw_x,PN),(FX(PN),PN)],TP)
    # bedroom/bath wall
    nb=X(bw); wall([(nb,PN),(nb,NE(nb))],TP)
    # labels
    ylabk=(YK+YH)/2
    lab((X(e)+X(w))/2,2.2,'living',u); lab((X(0)+X(w))/2,ylabk,'kitchen',u)
    # loggia
    lx=(chunk_mid+X(e))/2 if e>0 else (chunk_mid+pw_x)/2
    lab(lx,2.0,'balcony',u)
    door(pw_x if e==0 else X(e),2.0 if e==0 else 2.0,0.9 if e==0 else 0.9)
    # hall / storeroom
    sw=1.1 if store else 0
    if store:
        sx=X(w-sw); wall([(sx,YH),(sx,PN)],TP)
        lab((sx+X(w))/2,(YH+PN)/2,'storeroom',u); door(sx,(YH+PN)/2,0.8)
    lab((X(0)+X(w-sw))/2,(YH+PN)/2,'corridor',u)
    door(pw_x,8.5,1.0,'entrance')
    door((X(0)+X(w-sw))/2,YH,0.9)
    # bedroom (incl niche) and bath
    lab((niche_x+nb)/2,10.8,'bedroom',u); door(X(bw-0.6),PN,0.8)
    lab((nb+X(w))/2,10.8,'bathroom',u); door(X(min(bw+0.5, w-sw-0.06-0.45)),PN,0.8)
# unit 0 (E-type, core east)
def unit0():
    xb=info[1]['SW']-TC/2; xbC=info[1]['SW']
    top=10.66-F
    wall([(4.6,SE(4.6)),(4.6,4.1)],0)
    wall([(4.6,4.1),(xbC,4.1)],TP)
    wall([(4.6,4.1),(4.6,6.0)],TP)
    wall([(0.1,6.0),(4.6,6.0)],TP)
    wall([(3.6,6.0),(3.6,10.66-F/2)],TP)
    wall([(3.6,7.6),(xbC,7.6)],TP)
    wall([(5.45,7.6),(5.45,10.66-F/2)],TP)
    lab(2.5,3,'living',0); lab(5.6,2,'kitchen',0); lab(5.6,5,'corridor',0)
    lab(1.9,8.2,'bedroom',0); lab(4.5,9,'bathroom',0); lab(6.0,9,'storeroom',0)
    lab(7.8,2,'balcony',0)
    door(xbC,4.95,1.0,'entrance'); door(4.6,5.3,0.9); door(3.6,6.8,0.8); door(4.5,7.6,0.8); door(6.0,7.6,0.8)
    door(xbC,2.0,0.9)
unit0()
i1,i2,i3=info[1],info[2],info[3]
B1=P['B1']; B2=P.get('B2') or (i2['PE']+i3['PW'])/2
wall([(B1,SE(B1)),(B1,NE(B1))],TD); wall([(B2,SE(B2)),(B2,NE(B2))],TD)
punit(1,i1['PE']+TC/2,B1-TD/2,1,i1['PE'],i1['SE']+TC/2,P['e1'],i1['mid'],NE,bw=B1-TD/2-i1['PE']-TC/2-2.0,store=False)
punit(2,B1+TD/2,i2['PW']-TC/2,-1,i2['PW'],i2['SW']-TC/2,P['e2'],i2['mid'],NE,bw=i2['PW']-TC/2-B1-TD/2-2.3)
punit(3,i2['PE']+TC/2,B2-TD/2,1,i2['PE'],i2['SE']+TC/2,P['e3'],i2['mid'],NE,bw=2.3)
punit(4,B2+TD/2,i3['PW']-TC/2,-1,i3['PW'],i3['SW']-TC/2,P['e4'],i3['mid'],NE,bw=2.3)
punit(5,i3['PE']+TC/2,48.6,1,i3['PE'],i3['SE']+TC/2,0,i3['mid'],NE,store=True,east=True)
R=lambda p:[round(v,2) for v in tog(p)]
out={"facade":F,
 "walls":[{"path":[R(p) for p in pts],"thickness":math.floor(t*100+1e-6)/100} for pts,t in W],
 "labels":[dict({"at":R(p),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":R(p),"width":w,"kind":k} for p,w,k in D]}
json.dump(out,open('layout.json','w'))
