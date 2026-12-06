import sys, json; sys.path.insert(0,'/home/agent/work')
from geo import *
import lay
from shapely.geometry import Polygon, LineString
def r(p): return [round(p[0],2), round(p[1],2)]
walls=[{'path':[list(W(p)) for p in w['path']],'thickness':w['thickness']} for w in lay.W]
# shaft ring
sh=Polygon(d['cores'][2]['polygon']).buffer(0.1, join_style=2)
walls.append({'path':[r(p) for p in sh.exterior.coords],'thickness':0.1})
labels=[dict(l, at=list(W(l['at']))) for l in lay.Lb]
doors=[dict(x, at=list(W(x['at']))) for x in lay.Dr]
out={'facade':lay.F,'walls':walls,'labels':labels,'doors':doors}
json.dump(out, open('layout.json','w'))
# checks
for k in d['cores']:
    cp=Polygon(k['polygon'])
    for w in walls:
        g=LineString(w['path']).buffer(max(w['thickness'],0.002)/2, cap_style=2, join_style=2)
        a=g.intersection(cp).area
        if a>1e-4: print('OVERLAP', k['type'], round(a,4), w['path'][:2])
from check import analyze
analyze(out['facade'], walls, labels, doors, png='world.png', world=True)
