import json
from shapely.geometry import LineString,Point
from geo import OUTL,G,L
FAC=0.3
def F(x,y,dr):
    dx,dy={'N':(0,1),'S':(0,-1),'E':(1,0),'W':(-1,0)}[dr]
    ray=LineString([(x,y),(x+dx*30,y+dy*30)])
    inter=ray.intersection(OUTL.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    pts=[p for p in pts if p.geom_type=='Point']
    p=min(pts,key=lambda q:Point(x,y).distance(q))
    return (round(p.x-dx*FAC/2,3),round(p.y-dy*FAC/2,3))
W=[];LB=[];DR=[]
def wall(t,*pts): W.append((t,pts))
def lab(x,y,typ,u=None): LB.append((x,y,typ,u))
def door(x,y,w=0.8,k='room'): DR.append((x,y,w,k))
DEM=0.25; PT=0.12; LG=0.2
ARGS={}
exec(open('plan.py').read())
def r(p): g=G(p); return [round(g[0],2),round(g[1],2)]
lay={'facade':FAC,'walls':[{'path':[r(p) for p in pts],'thickness':t} for t,pts in W],
 'labels':[dict(at=r((x,y)),type=t,**({} if u is None else {'unit':u})) for x,y,t,u in LB],
 'doors':[{'at':r((x,y)),'width':w,'kind':k} for x,y,w,k in DR]}
json.dump(lay,open('layout.json','w'))
if __name__=='__main__':
    from sim import simulate
    simulate(lay)
