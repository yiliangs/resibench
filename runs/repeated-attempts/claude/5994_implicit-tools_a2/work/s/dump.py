import json,math,sys
from render import build,inp
from shapely.geometry import Point
from shapely import affinity
L=json.load(open('layout.json'))
free,pieces,wallu=build(L)
for l in L['labels']:
    pt=Point(l['at'])
    for p in pieces:
        if p.contains(pt):
            for fr,ang in (('A',26.5176),('B',21.36)):
                q=affinity.rotate(p,-ang,origin=(0,0))
                q=q.simplify(0.02)
                print(l.get('unit'),l['type'],fr,[(round(x,2),round(y,2)) for x,y in q.exterior.coords])
