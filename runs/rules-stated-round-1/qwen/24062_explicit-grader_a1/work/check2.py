import sys, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
sys.path.insert(0,'/home/agent/work')
from convert import convert
import build

DATA=build.DATA; layout=build.layout
outline, interior, parts, rooms, cores, walls = convert(DATA['outline'], DATA['cores'], layout)
core_u = unary_union(cores)
corr = [r for r in rooms if r['label'].get('unit') is None]
cu = unary_union([r['poly'] for r in corr])

# demising: units touching each other / corridor / cores
prob=[]
for i,a in enumerate(rooms):
    if a['poly'] is None: continue
    for b in rooms[i+1:]:
        if b['poly'] is None: continue
        ua,ub=a['label'].get('unit'),b['label'].get('unit')
        if ua==ub: continue
        d=a['poly'].distance(b['poly'])
        if d < 0.05:
            prob.append(('touch',a['label'],b['label'],round(d,4)))
for r in rooms:
    if r['poly'] is None or r['label'].get('unit') is None: continue
    d=r['poly'].distance(core_u)
    if d<0.05: prob.append(('core-touch',r['label'],round(d,4)))
print('demising problems:',prob)

# corridor 1.2m disc route
er = cu.buffer(-0.6)
comps = list(er.geoms) if er.geom_type=='MultiPolygon' else [er]
print('corridor eroded comps:',[round(c.area,2) for c in comps])
stair = cores[0]
for c in comps:
    print('  comp area %.2f touches stair: %s' % (c.area, c.distance(stair)<0.61))
for d in layout['doors']:
    if d['kind']!='entrance': continue
    p=Point(d['at'])
    hit=[i for i,c in enumerate(comps) if c.distance(p)<0.75]
    print('entrance',d['at'],'eroded comps within 0.75:',hit)

# escape length estimate: room centroid -> door -> entrance -> stair (manhattan-ish through doors)
print('stair dist from corridor points:', [round(cu.distance(stair),3)])
