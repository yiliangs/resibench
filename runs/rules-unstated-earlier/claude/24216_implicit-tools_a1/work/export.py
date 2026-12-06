import json
from geo import *
from gen import make,P
import conv
from shapely.geometry import Polygon
L=make(P)
def tr(p): return inv(p)
G={'facade':0.3,
   'walls':[{'path':[tr(p) for p in w['path']],'thickness':w['thickness']} for w in L['walls']],
   'labels':[dict(l,at=tr(l['at'])) for l in L['labels']],
   'doors':[dict(d,at=tr(d['at'])) for d in L['doors']]}
json.dump(G,open('layout.json','w'))
# global check: swap geometry
conv.OL=Polygon(O)
conv.CORE=conv.unary_union([Polygon(ST['exterior'],ST['holes']),Polygon(EL)])
conv.report(G)
