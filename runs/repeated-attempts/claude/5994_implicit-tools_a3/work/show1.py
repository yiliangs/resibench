from data import D
from render import *
from frames import rot
import sys
ang=float(sys.argv[1]); fn=sys.argv[2]
def tr(pts): return [rot(p,ang) for p in pts]
o=Polygon(tr(D['outline']))
minx,miny,maxx,maxy=o.bounds
from shapely import affinity
o=affinity.translate(o,0,0)
class C2(Canvas):
    pass
c=Canvas(45,45,18,margin=0)
# shift so that local coords show; set window x 10..55? use offset
c.ymax=40; c.m=0
off=(10,-10)
def sh(g): return affinity.translate(g,-off[0],-off[1])
c.grid()
c.fill(sh(o),(230,230,200))
for cr in D['cores']:
    p=cr['polygon']
    g=Polygon(tr(p['exterior']),[tr(h) for h in p['holes']]) if isinstance(p,dict) else Polygon(tr(p))
    c.fill(sh(g),(200,80,80) if cr['type']=='staircase' else (80,80,200))
c.save(fn)
print('grid origin lines: x=%d+5k, y=%d+5k'%(off[0],off[1]))
