import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import check
from check import to_xy, OUT, CORES

def coarse(vs, um, un, fac=0.25):
    W=[]
    def wall(pts,t=0.15): W.append({'path':[to_xy(p) for p in pts],'thickness':t})
    wall([(8.0,vs),(14.2,vs)])          # unit2 top / corridor
    wall([(17.89,vs),(24.0,vs)])        # unit3 top / unit1
    wall([(14.2,3.68),(14.2,12.4)])     # stair west
    wall([(17.89,3.68),(17.89,12.4)])   # stair east
    wall([(14.2,3.68),(17.89,3.68)])    # stair south
    wall([(14.2,12.4),(17.89,12.4)])    # lobby south (stair top)
    wall([(17.89,12.4),(17.89,14.1)])   # lobby east
    wall([(8.0,14.1),(17.89,14.1)])     # north units south wall (unit0 over corridor+lobby)
    wall([(un,14.1),(un,23.4)])         # north demising
    wall([(um,-2.5),(um,3.68)])         # south-mid split
    wall([(11.0,-2.5),(21.13,-2.5)])    # south balcony wall
    wall([(um,-4.5),(um,-2.5)])         # south balcony split
    wall([(13.34,21.46),(18.9,21.46)])  # north balcony wall
    wall([(un,21.46),(un,23.3)])        # north balcony split
    wall([(15.94,1.26),(16.21,1.26),(16.21,3.55),(15.94,3.55),(15.94,1.26)],0.12)
    wall([(16.02,17.17),(16.19,17.17),(16.19,17.45),(16.02,17.45),(16.02,17.17)],0.12)
    labels=[
        {'at':to_xy((10.5,(-2.5+vs)/2)),'type':'living','unit':2},
        {'at':to_xy((20.5,(-2.5+vs)/2)),'type':'living','unit':3},
        {'at':to_xy((10.0,18.0)),'type':'living','unit':0},
        {'at':to_xy((20.0,18.0)),'type':'living','unit':1},
        {'at':to_xy((13.5,13.2)),'type':'corridor'},
        {'at':to_xy(((11+um)/2,-3.4)),'type':'balcony','unit':2},
        {'at':to_xy(((um+21.13)/2,-3.4)),'type':'balcony','unit':3},
        {'at':to_xy(((13.34+un)/2,22.3)),'type':'balcony','unit':0},
        {'at':to_xy(((un+18.9)/2,22.3)),'type':'balcony','unit':1},
    ]
    return {'facade':fac,'walls':W,'labels':labels,'doors':[]}

def score(lay):
    units,pub,unused,faces,bad=check.report(lay,verbose=False)
    nets={u:sum(a for _,a in rooms) for u,rooms in units.items()}
    tgt={0:67,1:67,2:85,3:87}
    err=sum(abs(nets.get(u,0)-tgt[u]) for u in tgt)
    return err,nets,pub,unused,bad

if __name__=='__main__':
    best=None
    for vs in [10.5,11,11.5,12,12.3]:
        for um in [15.5,16,16.5,17]:
            for un in [16.5,17,17.5,18,18.5]:
                lay=coarse(vs,um,un)
                err,nets,pub,unused,bad=score(lay)
                if bad: continue
                if best is None or err<best[0]:
                    best=(err,vs,um,un,nets,pub,unused)
    print('BEST',best)
    err,vs,um,un,nets,pub,unused=best
    check.report(coarse(vs,um,un))
