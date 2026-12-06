import json, tool, geo
from shapely.geometry import Polygon
from d2 import D
out=tool.export(D,'layout.json')
# re-verify in global coordinates
geo_out=Polygon(geo.d['outline']); cores=[(c['type'],Polygon(c['polygon'])) for c in geo.d['cores']]
tool.OUT=geo_out; tool.CORES=cores
G=json.load(open('layout.json'))
for k in ('labels','doors'):
    for x in G[k]: x['at']=tuple(x['at'])
tool.report(G); tool.doorcheck(G)
