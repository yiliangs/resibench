import json,sys
from shapely.geometry import Point
from shapely.ops import unary_union
sys.path.insert(0,'/home/agent/work/dev')
import walls as B
from model import OUT, simulate
res,comps,free=simulate(None,B.W,B.labels,B.doors)
print('num comps', len(comps))
for c in sorted(comps,key=lambda c:-c.area)[:6]:
    labs=[l['type']+str(l.get('unit')) for l,p in res if p is not None and p.equals(c)]
    print(round(c.area,2), c.bounds, labs)
