import json, math
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from geo import OUT, CORES, to_local

js = json.load(open('/home/agent/work/layout.json'))
f = js['facade']
inner = OUT.buffer(-f, join_style=2)
facband = OUT.difference(inner)

def wband(w):
    ls = LineString(w['path']); t=w['thickness']
    return ls.buffer(max(t,0.001)/2.0, cap_style=2, join_style=2)

walls = js['walls']
cu = unary_union(CORES)
allb = unary_union([facband]+[wband(w) for w in walls]+[cu])
free = OUT.difference(allb)
polys=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>1e-6]
def space_of(p):
    pt=Point(p)
    for i,g in enumerate(polys):
        if g.contains(pt): return i
    return None
lab_space={}
for l in js['labels']:
    lab_space[space_of(l['at'])]=l

# thickness limits
mx=max([w['thickness'] for w in walls]+[f])
print('max thickness', mx, '(limit 0.45)', 'OK' if mx<=0.45 else 'FAIL')
# coverage
unl=sum(g.area for i,g in enumerate(polys) if i not in lab_space)
print('coverage %.4f'%(1-unl/OUT.area), 'OK' if 1-unl/OUT.area>=0.95 else 'FAIL')
# core overlap by walls
wo=unary_union([wband(w) for w in walls])
ov=wo.intersection(cu).area
print('wall overlap into cores %.4f m2'%ov)
# labels inside cores?
for l in js['labels']:
    if cu.contains(Point(l['at'])): print('LABEL IN CORE', l)
# door connectivity: cut door opening, see which spaces join
def door_rect(d):
    p=d['at']; wd=d['width']
    # find wall containing p
    best=None
    for w in walls:
        ls=LineString(w['path'])
        if ls.distance(Point(p))<0.06 and w['thickness']>0:
            best=w; break
    if best is None: return None,None
    ls=LineString(best['path'])
    # project p onto wall, get tangent
    pr=ls.project(Point(p)); pt=ls.interpolate(pr)
    eps=0.05
    a=ls.interpolate(max(pr-eps,0)); b=ls.interpolate(min(pr+eps,ls.length))
    tx,ty=b.x-a.x,b.y-a.y; L=math.hypot(tx,ty); tx,ty=tx/L,ty/L
    nx,ny=-ty,tx
    t=best['thickness']
    c=[(pt.x+tx*wd/2+nx*t/2, pt.y+ty*wd/2+ny*t/2),
       (pt.x+tx*wd/2-nx*t/2, pt.y+ty*wd/2-ny*t/2),
       (pt.x-tx*wd/2-nx*t/2, pt.y-ty*wd/2-ny*t/2),
       (pt.x-tx*wd/2+nx*t/2, pt.y-ty*wd/2+ny*t/2)]
    return Polygon(c), best
print('--- doors ---')
for d in js['doors']:
    rect,w=door_rect(d)
    if rect is None:
        print('  DOOR NOT ON WALL', d); continue
    # spaces on either side of the wall near door
    nb=free.intersection(rect.buffer(0.02))
    # determine the two adjacent spaces by sampling just outside rect along normal
    ls=LineString(w['path']); pr=ls.project(Point(d['at'])); pt=ls.interpolate(pr)
    eps=0.05; a=ls.interpolate(max(pr-eps,0)); b=ls.interpolate(min(pr+eps,ls.length))
    tx,ty=b.x-a.x,b.y-a.y; L=math.hypot(tx,ty); nx,ny=-ty/L,tx/L
    off=w['thickness']/2+0.15
    s1=space_of((pt.x+nx*off,pt.y+ny*off)); s2=space_of((pt.x-nx*off,pt.y-ny*off))
    def nm(s):
        if s is None: return 'CORE/ext'
        l=lab_space.get(s); return (l['type']+(' u%d'%l['unit'] if 'unit' in l else ' pub')) if l else 'UNLAB'
    print('  %-9s w=%.2f  %s <-> %s'%(d['kind'],d['width'],nm(s1),nm(s2)))
