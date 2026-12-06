import json, math, sys
sys.path.insert(0,'scripts')
from local import toG, d
FAC=0.25
VB, VT = 0.12, 13.02   # wall ends inside facade band
walls=[]; labels=[]; doors=[]
def W(pts,t): walls.append((pts,t))
def Lb(p,typ,unit=None): labels.append((p,typ,unit))
def Dr(p,w,kind='room'): doors.append((p,w,kind))
def ring(x0,x1,y0,y1,t=0.12,tr=lambda p:p):
    h=t/2+0.015
    W([tr((x0-h,y0-h)),tr((x1+h,y0-h)),tr((x1+h,y1+h)),tr((x0-h,y1+h)),tr((x0-h,y0-h))],t)

TS=0.25  # stair wall
TP=0.30  # party wall
TB=0.15  # bedroom line / loggia
TI=0.12  # partitions

def mid_unit(us,d,up,sh,kind,ui,yl=7.5,lg=(3.6,9.35),entr=6.4):
    tr=lambda p:(round(us+d*p[0],3),p[1])
    def w(pts,t): W([tr(p) for p in pts],t)
    def lb(p,typ): Lb(tr(p),typ,ui)
    def dr(p,wd,k='room'): Dr(tr(p),wd,k)
    Wc=abs(up-us)
    xs=sorted([d*(u-us) for u in sh[0]]); ys=sh[1]
    sx0,sx1=xs[0]-0.075,xs[1]+0.075; sy0,sy1=ys[0]-0.075,ys[1]+0.075
    yb=3.75; xh=1.6; xr=sx1; xsplit=4.45; xst=5.75
    yh=sy0
    ring(xs[0],xs[1],ys[0],ys[1],TI,tr)
    w([(0,yb),(Wc,yb)],TB)
    w([(xh,yh),(Wc-0.19,yh)] if kind=='3.5' else [(xh,yh),(xr,yh)],TI)
    w([(xh,yh),(xh,yl)],TI)
    w([(xr,yh if kind=='3.5' else yb),(xr,yl)],TI)
    w([(0,yl),(xr,yl)],TI)
    w([(xr,yl),(Wc,yl)],0)
    w([(xsplit,VB),(xsplit,yb)],TI)
    # loggia
    lx,ly=lg
    w([(lx,VT),(lx,ly),(Wc,ly)],TB)
    lb((xsplit/2,2.0),'bedroom')
    if kind=='3.5':
        w([(xst,yb),(xst,yh)],TI)
        lb(((xsplit+Wc)/2,2.0),'bedroom')
        lb(((xst+Wc)/2,(yb+yh)/2),'storeroom')
        dr((xst,(yb+yh)/2),0.7)
        dr((xsplit+0.6,yb),0.8)
    else:
        lb(((xsplit+Wc)/2,2.0),'balcony')
        dr((xr+1.0,yb),0.9)
        dr((xr,(yb+yh)/2),0.9)
    dr((xsplit-0.6,yb),0.8)
    lb((0.8,(yb+yl)/2),'corridor')
    lb(((xh+xr)/2,(yh+yl)/2),'bathroom')
    dr(((xh+xr)/2,yh),0.8)
    lb(((xr+Wc)/2,(yh+yl)/2+0.3),'kitchen')
    lb((lx/2,(yl+VT)/2+0.5),'living')
    lb(((lx+Wc)/2,(ly+12.8)/2),'balcony')
    dr(((lx+Wc)/2,ly),1.0)
    dr((0.8,yl),0.9)
    dr((0,entr),1.0,'entrance')

shafts={k:None for k in []}
# B
mid_unit(11.845+TS/2, 1, 21.05, ((16.51,16.66),(5.19,5.98)),'3.5',1)
mid_unit(30.165-TS/2,-1, 21.05, ((25.41,25.55),(5.17,6.02)),'3.5',2)
mid_unit(32.705+TS/2, 1, 41.84, ((37.33,37.5),(5.14,6.06)),'3.5',3)
mid_unit(51.025-TS/2,-1, 41.84, ((46.24,46.38),(5.17,6.1)),'3.5',5)

# ---------- unit A (0), 2.5 rooms, west end
U=0
W([(9.16,VT),(9.16,5.115)],TS); W([(9.16,5.115),(8.975,5.115),(8.975,3.385),(9.24,3.385)],TI); W([(9.24,3.385),(9.24,VB)],TS)
W([(0.12,3.385),(8.975,3.385)],TI)
W([(5.0,VB),(5.0,3.385)],TB)
W([(6.5,3.385),(6.5,6.06),(9.16,6.06)],TI)
W([(5.2,3.385),(5.2,7.5)],TI)
W([(3.7,3.385),(3.7,5.46),(5.2,5.46)],TI)
ring(0.32,1.16,6.57,6.77)
W([(5.2,7.5),(9.16,7.5)],TI); W([(0.12,7.5),(5.2,7.5)],0)
AL=(4.8,9.1)
W([(AL[0],VT),(AL[0],AL[1]),(9.16,AL[1])],TB)
Lb((7.0,1.8),'bedroom',U); Lb((2.5,1.8),'balcony',U); Lb((7.7,4.7),'bathroom',U)
Lb((5.8,4.6),'corridor',U); Lb((4.45,4.4),'storeroom',U); Lb((2.3,5.5),'kitchen',U)
Lb((2.6,10.5),'living',U); Lb(((AL[0]+9.1)/2,11.0),'balcony',U)
Dr((9.16,6.8),1.0,'entrance'); Dr((5.85,3.385),0.8); Dr((6.5,4.9),0.8); Dr((5.2,4.45),0.7)
Dr((7.2,7.5),0.9); Dr((AL[0],10.2),1.0); Dr((2.5,3.385),0.9)
# ---------- unit F (4), 2.5 rooms, east end
U=4
W([(53.655,VB),(53.655,3.445)],0.2); W([(53.655,3.445),(53.955,3.445),(53.955,5.215),(53.655,5.215)],TI)
W([(53.655,5.215),(53.655,6.335)],0.2); W([(53.655,6.335),(53.885,6.335),(53.885,9.135),(53.6,9.135)],TI)
W([(53.6,9.135),(53.6,VT)],0.2)
W([(53.955,3.445),(62.75,3.445)],TI)
W([(57.96,VB),(57.96,3.445)],TB)
W([(53.885,6.335),(56.45,6.335),(56.45,9.135),(53.885,9.135)],TI)
W([(57.7,3.445),(57.7,7.5)],TI)
W([(57.7,5.56),(59.2,5.56),(59.2,3.445)],TI)
ring(61.72,62.61,6.65,6.78)
W([(56.45,7.5),(57.7,7.5)],TI); W([(57.7,7.5),(62.75,7.5)],0)
FL=(57.9,9.135)
W([(56.45,FL[1]),(FL[0],FL[1]),(FL[0],VT)],TB)
Lb((55.8,1.8),'bedroom',U); Lb((60.3,1.8),'balcony',U); Lb((55.1,7.7),'bathroom',U)
Lb((55.5,4.8),'corridor',U); Lb((58.45,4.5),'storeroom',U); Lb((60.8,5.5),'kitchen',U)
Lb((60.2,10.5),'living',U); Lb((55.3,11.0),'balcony',U)
Dr((53.655,5.775),0.95,'entrance'); Dr((56.6,3.445),0.8); Dr((55.2,6.335),0.8); Dr((57.7,4.5),0.7)
Dr((57.07,7.5),0.9); Dr((FL[0],10.5),1.0); Dr((60.5,3.445),0.9)
# stair walls (local)
W([(11.97,VB),(11.97,2.31),(11.92,11.69),(11.92,VT)],TS)
W([(30.04,VB),(30.04,VT)],TS)
W([(32.83,VB),(32.83,2.3),(32.78,11.7),(32.78,VT)],TS)
W([(50.9,VB),(50.9,VT)],TS)
# party walls with shaft rings
for (u0,u1,v0,v1),uc in [((20.93,21.16,3.84,6.01),21.05),((41.73,41.95,3.84,6.08),41.84)]:
    ring(u0,u1,v0,v1,TI)
    W([(uc,VB),(uc,v0-0.075)],TP); W([(uc,v1+0.075),(uc,VT)],TP)

out={"facade":FAC,"walls":[],"labels":[],"doors":[]}
r2=lambda p:[round(c,2) for c in toG(p)]
for pts,t in walls: out['walls'].append({"path":[r2(p) for p in pts],"thickness":t})
for p,typ,u in labels:
    e={"at":r2(p),"type":typ}
    if u is not None: e['unit']=u
    out['labels'].append(e)
for p,wd,k in doors: out['doors'].append({"at":r2(p),"width":wd,"kind":k})
json.dump(out,open('layout.json','w'))
json.dump({'walls':walls,'labels':labels,'doors':doors},open('local_layout.json','w'))
