import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geom import DATA, outline, to_st, to_xy

out = json.load(open('layout.json'))
F = out['facade']
interior = outline.buffer(-F, join_style=2)
cores = [Polygon(c['polygon']) for c in DATA['cores']]
core_u = unary_union(cores)
wps = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
       for w in out['walls'] if w['thickness'] > 0]
wu = unary_union(wps)
zl = [LineString(w['path']) for w in out['walls'] if w['thickness'] == 0]
lw = unary_union([interior.boundary, core_u.boundary, wu.boundary] + zl)
faces = [f for f in polygonize(lw)
         if interior.contains(f.representative_point())
         and not core_u.intersects(f.representative_point())
         and not wu.intersects(f.representative_point())]
info = []
for f in faces:
    lab = next((L for L in out['labels'] if f.contains(Point(L['at']))), None)
    info.append((f, lab))

print('=== coordinate precision ===')
bad = 0
for w in out['walls']:
    for p in w['path']:
        if round(p[0],2)!=p[0] or round(p[1],2)!=p[1]: bad+=1
for L in out['labels']:
    p=L['at']
    if round(p[0],2)!=p[0] or round(p[1],2)!=p[1]: bad+=1
for D in out['doors']:
    p=D['at']
    if round(p[0],2)!=p[0] or round(p[1],2)!=p[1]: bad+=1
print('bad precision coords:', bad)

print('=== labels clear of walls ===')
for L in out['labels']:
    p = Point(L['at'])
    if wu.contains(p) or core_u.contains(p) or not interior.contains(p):
        print('LABEL IN WALL/CORE/OUTSIDE', L)

print('=== room counts & min sizes ===')
prog = {p['unit_index']: p for p in DATA['programme']}
rooms = {}
for f, lab in info:
    if lab is None or lab.get('unit') is None: continue
    rooms.setdefault(lab['unit'], []).append((lab['type'], f.area, f))
minsize = {'bedroom': 10, 'living': 14, 'kitchen': 5, 'bathroom': 2.4, 'storeroom': 1.5, 'corridor': 1.0}
for u in sorted(rooms):
    cnt = {'living':0,'bedroom':0,'kitchen':0}
    for typ, a, f in rooms[u]:
        if typ in cnt: cnt[typ]+=1
        if typ in minsize and a < minsize[typ]-0.05:
            print(f'  SMALL u{u} {typ} {a:.2f} < {minsize[typ]}')
    swiss = cnt['living']+cnt['bedroom']+0.5*cnt['kitchen']
    ok = abs(swiss - prog[u]['rooms'])<1e-6
    print(f'  u{u}: living {cnt["living"]} bed {cnt["bedroom"]} kit {cnt["kitchen"]} -> {swiss} Zi (target {prog[u]["rooms"]}) {"OK" if ok else "MISMATCH"}')

print('=== habitable rooms touch facade ===')
facade_band = outline.difference(interior)
for u in sorted(rooms):
    for typ, a, f in rooms[u]:
        if typ in ('living','bedroom'):
            if f.intersection(facade_band).length < 0.3 and f.intersection(outline.boundary).length < 0.3:
                # check distance to outline
                if f.distance(outline.boundary) > F+0.05:
                    print(f'  NO FACADE u{u} {typ} {a:.2f}')

print('=== demising: unit faces must not touch core or other unit without wall ===')
# adjacency of faces sharing boundary length
for i in range(len(info)):
    fi, li = info[i]
    if li is None: continue
    for j in range(i+1, len(info)):
        fj, lj = info[j]
        if lj is None: continue
        shared = fi.boundary.intersection(fj.boundary)
        if shared.length > 0.15:
            ui, uj = li.get('unit'), lj.get('unit')
            if ui != uj:
                print(f'  UNIT LEAK u{ui}:{li["type"]} <-> u{uj}:{lj["type"]} len {shared.length:.2f}')
# unit face touching core
for f, lab in info:
    if lab is None or lab.get('unit') is None: continue
    if f.intersection(core_u.boundary).length > 0.15:
        print(f'  CORE TOUCH u{lab["unit"]}:{lab["type"]} len {f.intersection(core_u.boundary).length:.2f}')

print('=== doors fit within wall & connect ===')
def side(pt):
    for f, lab in info:
        if f.contains(Point(pt)): return lab, f
    for c in cores:
        if c.contains(Point(pt)): return {'type':'CORE'}, c
    return None, None
for D in out['doors']:
    p = np.array(D['at'])
    # find wall containing point
    containing = [w for w in out['walls'] if w['thickness']>0 and
                  LineString(w['path']).buffer(w['thickness']/2+0.001, cap_style=2, join_style=2).contains(Point(p))]
    if not containing:
        print('  DOOR NOT IN WALL', D); continue
    # direction from wall path
    w = containing[0]
    pts = np.array(w['path'])
    # nearest segment direction
    best=None
    for a,bb in zip(pts[:-1],pts[1:]):
        ab=bb-a; L2=ab@ab
        tt=np.clip((p-a)@ab/L2,0,1) if L2>0 else 0
        proj=a+tt*ab; dist=np.linalg.norm(p-proj)
        if best is None or dist<best[0]: best=(dist,ab/np.linalg.norm(ab),a,bb,tt,L2)
    dist,dirv,a,bb,tt,L2=best
    seglen=math.sqrt(L2)
    half=D['width']/2
    # distance along segment from ends
    along=tt*seglen
    if along-half < -0.02 or along+half > seglen+0.02:
        print(f'  DOOR OVERFILLS WALL seglen {seglen:.2f} width {D["width"]} at {D["at"]}')
    # connectivity
    n=np.array([-dirv[1],dirv[0]])
    la,_=side(p+n*(w['thickness']/2+0.15)); lb,_=side(p-n*(w['thickness']/2+0.15))
    if la is None or lb is None or la is lb:
        print('  DOOR NO CONNECT', D['at'], D['kind'])

print('=== entrances ===')
for D in out['doors']:
    if D['kind']!='entrance': continue
    p=np.array(D['at'])
    w=next((w for w in out['walls'] if w['thickness']>0 and LineString(w['path']).buffer(w['thickness']/2+0.001,cap_style=2,join_style=2).contains(Point(p))),None)
    if w is None: print('  entrance not in wall', D); continue
    pts=np.array(w['path']); best=None
    for a,bb in zip(pts[:-1],pts[1:]):
        ab=bb-a; L2=ab@ab; tt=np.clip((p-a)@ab/L2,0,1) if L2>0 else 0
        proj=a+tt*ab; dist=np.linalg.norm(p-proj)
        if best is None or dist<best[0]: best=(dist,ab/np.linalg.norm(ab))
    dirv=best[1]; n=np.array([-dirv[1],dirv[0]])
    la,_=side(p+n*(w['thickness']/2+0.15)); lb,_=side(p-n*(w['thickness']/2+0.15))
    def desc(l): return 'CORE' if l and l['type']=='CORE' else (f"u{l.get('unit')}:{l['type']}" if l else 'NONE')
    print('  entrance', D['at'], desc(la), '<->', desc(lb))
print('DONE')
