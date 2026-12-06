import sys; sys.path.insert(0,'/home/agent/work/tools')
from frame import *
from shapely.geometry import Polygon, box, LineString, MultiPolygon
from shapely.ops import unary_union
J=dict(join_style=2, mitre_limit=10)
groups=[[],[],[]]
for t,p in cores_l:
    P=Polygon(p).buffer(0)
    y=P.centroid.y
    gi=0 if y<-2 else (1 if y<16 else 2)
    groups[gi].append((t,P))
def core_group(gi):
    U=unary_union([P for t,P in groups[gi]])
    closed=U.buffer(0.2,**J).buffer(-0.2,**J)
    closed=closed.simplify(0.01)
    gaps=closed.difference(U)
    return U,closed,gaps
if __name__=='__main__':
    for gi in range(3):
        U,closed,gaps=core_group(gi)
        print(gi,'closed',[(round(x,3),round(y,3)) for x,y in closed.exterior.coords])
        gl=[gaps] if gaps.geom_type=='Polygon' else list(gaps.geoms)
        for g in gl:
            if g.area>1e-4: print('  gap',round(g.area,4),[(round(x,3),round(y,3)) for x,y in g.exterior.coords])
