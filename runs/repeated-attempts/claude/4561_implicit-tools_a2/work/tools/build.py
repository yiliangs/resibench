import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(0.02-8.33,35.29-3.61); O=(3.61,8.32); SH=3.87
ca,sa=math.cos(ang),math.sin(ang)
def G(p):  # local shifted -> global
    x,y=p[0]-SH,p[1]
    return (O[0]+x*ca-y*sa, O[1]+x*sa+y*ca)
outline=Polygon(d['outline'])
P15=outline.buffer(-0.15,join_style=2)
TOP,BOT=15.5,-1.5; LEFT,RIGHT=-1.5,38.5
walls=[];labels=[];doors=[]
def W(pts,t,mir):
    walls.append(([(36.84-x if mir else x,y) for x,y in pts],t))
def L(p,typ,unit,mir):
    labels.append(((36.84-p[0] if mir else p[0],p[1]),typ,unit))
def D(p,w,kind,mir):
    doors.append(((36.84-p[0] if mir else p[0],p[1]),w,kind))
def half(mir,X1,XS,X2,YS,YB,YT,uW,uS,uM):
    WSx=X1-0.125; ESx=X2+0.125; NSy=YT+0.125
    CY=4.38; WY=4.95; XSM=13.3; MID=18.42; XN=11.15
    # stair / corridor / party walls
    W([(WSx,CY),(WSx,TOP)],0.25,mir)
    W([(WSx,NSy),(ESx,NSy)],0.25,mir)
    W([(ESx,CY),(ESx,TOP)],0.25,mir)
    W([(XN,NSy),(XN,TOP)],0.25,mir)
    W([(WSx,CY),(ESx,CY)],0.3,mir)
    W([(LEFT,WY),(WSx,WY)],0.25,mir)
    W([(XSM,BOT),(XSM,CY)],0.25,mir)
    # U_S internals
    W([(WSx,BOT),(WSx,CY)],0.1,mir)
    W([(4.8,BOT),(4.8,WY)],0,mir)
    W([(WSx,2.29),(9.85,2.29)],0.1,mir)
    W([(9.85,BOT),(9.85,CY)],0.1,mir)
    L((2.5,2.5),'living',uS,mir); L((6.1,2.5),'kitchen',uS,mir)
    L((8.6,1.3),'bathroom',uS,mir); L((8.6,3.3),'corridor',uS,mir); L((11.6,2.3),'bedroom',uS,mir)
    D((8.6,CY),1.0,'entrance',mir); D((WSx,3.3),0.8,'room',mir); D((8.6,2.29),0.7,'room',mir); D((9.85,3.3),0.8,'room',mir)
    # U_W internals
    W([(LEFT,9.15),(4.45,9.15)],0.1,mir)
    W([(4.45,WY),(4.45,11.0)],0.1,mir)
    W([(4.45,11.0),(4.45,TOP)],0,mir)
    W([(6.0,WY),(6.0,7.9)],0.1,mir)
    W([(4.45,7.9),(6.0,7.9)],0.1,mir)
    W([(4.45,11.0),(WSx,11.0)],0.1,mir)
    L((2.4,7.1),'bedroom',uW,mir); L((5.2,6.5),'bathroom',uW,mir); L((6.0,9.5),'corridor',uW,mir)
    L((2.4,11.5),'living',uW,mir); L((5.9,12.3),'kitchen',uW,mir); L((9.3,11.7),'bedroom',uW,mir)
    D((WSx,6.2),1.0,'entrance',mir); D((6.0,6.6),0.7,'room',mir); D((4.45,8.55),0.8,'room',mir)
    D((4.45,10.1),0.9,'room',mir); D((5.9,11.0),0.8,'room',mir); D((WSx,10.3),0.8,'room',mir)
    # U_M internals
    W([(ESx,CY),(16.25,CY)],0.1,mir)
    W([(16.25,CY),(MID,CY)],0,mir)
    W([(16.25,CY),(16.25,10.65)],0.1,mir)
    W([(16.25,7.65),(MID,7.65)],0.1,mir)
    W([(ESx,10.65),(MID,10.65)],0.1,mir)
    L((15.9,2.3),'living',uM,mir); L((17.3,6.0),'kitchen',uM,mir); L((17.3,9.1),'bathroom',uM,mir)
    L((15.55,7.5),'corridor',uM,mir); L((13.0,11.8),'bedroom',uM,mir); L((16.6,12.2),'bedroom',uM,mir)
    D((ESx,5.25),0.9,'entrance',mir); D((15.55,CY),0.8,'room',mir); D((16.25,9.1),0.7,'room',mir)
    D((15.55,10.65),0.8,'room',mir); D((ESx,10.15),0.8,'room',mir)
    L((10.3,5.9),'corridor',None,mir)
half(False,7.54,13.19,14.65,5.97,7.33,9.46,1,2,0)
half(True,36.84-29.27,36.84-23.66,36.84-22.19,6.0,7.37,9.5,3,4,5)
W([(18.42,BOT),(18.42,TOP)],0.25,False)

r2=lambda p:[round(p[0],2),round(p[1],2)]
out={"facade":0.3,"walls":[],"labels":[],"doors":[]}
for pts,t in walls:
    ls=LineString([G(p) for p in pts]).intersection(P15)
    if ls.geom_type!='LineString': print('clip issue',pts,ls.geom_type); ls=max(ls.geoms,key=lambda g:g.length)
    out['walls'].append({"path":[r2(c) for c in ls.coords],"thickness":t})
for p,typ,u in labels:
    e={"at":r2(G(p)),"type":typ}
    if u is not None: e["unit"]=u
    out['labels'].append(e)
for p,w,k in doors:
    out['doors'].append({"at":r2(G(p)),"width":w,"kind":k})
json.dump(out,open('/home/agent/work/layout.json','w'))
