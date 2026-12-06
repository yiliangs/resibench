import sys; sys.path.insert(0,'/home/agent/work/tools')
from spec import *
inner,Wl,core,geoms,wp=build(spec)
for g in geoms:
    for pt in [(1.9,5.9),(9.0,2.5)]:
        if g.contains(Point(pt)): print(pt, g.bounds, len(g.exterior.coords)); print([tuple(round(v,3) for v in c) for c in g.exterior.coords])
