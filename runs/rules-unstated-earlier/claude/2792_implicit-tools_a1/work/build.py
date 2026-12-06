import json,math
from shapely.geometry import Polygon,LineString,LinearRing,Point
from shapely.ops import unary_union
from geo import d,rot,unrot
F=0.25
walls=[];labels=[];doors=[]
def W(path,t): walls.append(dict(path=[list(p) for p in path],thickness=t,local=True))
def L(p,typ,u=None):
    l=dict(at=list(p),type=typ,local=True)
    if u is not None:l['unit']=u
    labels.append(l)
def D(p,w,k='room'): doors.append(dict(at=list(p),width=w,kind=k,local=True))
# lobby / staircase walls
for (ys,yn,ym) in [(9.365,12.115,10.74),(26.065,28.815,27.44)]:
    W([(-1.1,ys),(9.0,ys)],0.25); W([(-1.1,yn),(9.0,yn)],0.25)
    W([(9.0,ys),(9.0,yn)],0.25)
    W([(9.0,ym),(15.7,ym)],0.25)
    L((7.9,ym),'corridor')
    # west balcony walls
    W([(1.145,ys-2.97),(1.145,ys)],0.25); W([(1.145,yn),(1.145,yn+2.99)],0.25)
# east balcony walls
W([(13.435,6.5),(13.435,15.0)],0.25); W([(13.435,23.2),(13.435,31.7)],0.25)
# party wall
W([(0.9,19.09),(13.7,19.09)],0.3)

def unit(u,ylob,ymid,sgn,yend,kind='3.5',shaft=False):
    # sgn=-1: unit south of lobby (ylob = wall y), rooms toward smaller y
    Y=lambda off: round(ylob+sgn*off,3)   # off measured from lobby wall
    yb1=Y(4.165); ycor=Y(3.165); yb2=Y(1.865); ykit=Y(3.965)
    # x=3.83 wall
    if shaft:
        W([(3.83,yend),(3.83,3.50)],0.1); W([(3.83,5.59),(3.83,ylob)],0.1)
        W([(1.0,yb1),(3.70,yb1)],0.1)
    else:
        W([(3.83,yend),(3.83,ylob)],0.1); W([(1.0,yb1),(3.83,yb1)],0.1)
    W([(3.83,ycor),(9.0,ycor)],0.1)
    W([(3.83,yb2),(7.0,yb2)],0.1); W([(7.0,yb2),(7.0,ylob)],0.1)
    if kind=='3.5':
        W([(9.0,yend),(9.0,ylob)],0.1)
    else:
        W([(9.0,ycor),(9.0,ylob)],0.1); W([(9.0,yend),(9.0,ycor)],0)
    W([(9.0,ykit),(13.45,ykit)],0)
    m=lambda a,b:(a+b)/2
    L((2.5,m(yb1,ylob)),'bedroom',u); L((2.5,m(yb1,yend)),'bathroom',u)
    L((6.0,m(ycor,yend)),'bedroom' if kind=='3.5' else 'living',u)
    L((5.4,m(ycor,yb2)),'corridor',u); L((5.4,m(yb2,ylob)),'bathroom',u)
    L((11.2,m(ykit,ymid)),'living' if kind=='3.5' else 'dining',u)
    L((11.2,m(ykit,yend)),'kitchen',u)
    D((8.0,ylob),1.0,'entrance')
    D((2.3,yb1),0.8); D((3.83,m(ycor,yb2)),0.8); D((5.0,ycor),0.8); D((5.4,yb2),0.8)
    D((9.0,m(ycor,yb2)),0.9)
    # balconies
    ybw=Y(1.4); D((1.145,ybw),0.9); L((0.3,ybw),'balcony',u)
    D((13.435,ymid+sgn*1.9),0.9); L((14.5,ymid+sgn*1.9),'balcony',u)
unit(1,9.365,10.74,-1,2.18,shaft=True)
unit(2,12.115,10.74,+1,19.09)
unit(3,26.065,27.44,-1,19.09)
unit(0,28.815,27.44,+1,36.0,kind='2.5')
# shaft rings (in original coords)
out_walls=[]
for w in walls:
    out_walls.append(dict(path=[list(map(lambda v:round(v,2),unrot(p))) for p in w['path']],thickness=w['thickness']))
for k in d['cores']:
    if k['type']=='shaft':
        ring=Polygon(k['polygon']).buffer(0.06,join_style=2)
        pts=[[round(x,2),round(y,2)] for x,y in ring.exterior.coords]
        out_walls.append(dict(path=pts,thickness=0.12))
out=dict(facade=F,walls=out_walls,
  labels=[{k:([round(v,2) for v in unrot(l['at'])] if k=='at' else l[k]) for k in l if k!='local'} for l in labels],
  doors=[dict(at=[round(v,2) for v in unrot(x['at'])],width=x['width'],kind=x['kind']) for x in doors])
json.dump(out,open('layout.json','w'))
print(len(out_walls),len(labels),len(doors))
