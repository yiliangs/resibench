import json
from shapely.geometry import Polygon,LineString
from geo import *
o=json.load(open('layout.json'))
cores=[(c['type'],Polygon(c['polygon'])) for c in d['cores']]
for wl in o['walls']:
    g=LineString(wl['path']).buffer(max(wl['thickness']/2,0.002),cap_style=2,join_style=2)
    for ty,c in cores:
        a=g.intersection(c).area
        if a>0.001: print(ty,round(a,3),[[round(v,2) for v in L(p)] for p in wl['path']],wl['thickness'])
