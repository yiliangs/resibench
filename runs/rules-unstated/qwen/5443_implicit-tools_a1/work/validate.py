import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict
DATA=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(DATA['outline']); cores=[Polygon(c['polygon']) for c in DATA['cores']]
FAC=L['facade']
fb=outline.difference(outline.buffer(-FAC))
walls=[(LineString(w['path']),w['thickness']) for w in L['walls']]
wb=unary_union([ls.buffer(t/2,cap_style=2) for ls,t in walls if t>0])
print('max wall th',max(t for _,t in walls),'facade',FAC)
# labels clear of walls/facade
bad=0
for lab in L['labels']:
    p=Point(lab['at'])
    if wb.contains(p) or fb.contains(p): bad+=1; print('LABEL in wall',lab)
    if not outline.contains(p): print('LABEL outside',lab)
print('labels in wall:',bad,'/',len(L['labels']))
# doors on a wall centerline
for dr in L['doors']:
    p=Point(dr['at']); ok=False
    for ls,t in walls:
        if ls.distance(p)<0.06: ok=True;break
    if not ok: print('DOOR not on wall',dr)
# room counts
cnt=defaultdict(lambda:defaultdict(int))
for lab in L['labels']:
    if 'unit' in lab: cnt[lab['unit']][lab['type']]+=1
for k in range(9):
    c=cnt[k]; rooms=c['living']+c['bedroom']+0.5*c['kitchen']
    print('unit',k,'rooms',rooms,'target',DATA['programme'][k]['rooms'],dict(c))
# entrance per unit
ent=defaultdict(int)
for dr in L['doors']:
    if dr['kind']=='entrance':
        # find which unit space near
        pass
print('doors',len(L['doors']),'entrance',sum(1 for d in L['doors'] if d['kind']=='entrance'))
# coverage
spu_pts=[Point(l['at']) for l in L['labels']]
print('outline area',round(outline.area,1))
