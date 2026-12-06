import json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from collections import defaultdict

inp = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(inp['outline'])
FAC = lay['facade']
cores = []
for c in inp['cores']:
    p = c['polygon']
    if isinstance(p, dict): p = p['exterior']
    cores.append(Polygon(p))

inner = OUT.buffer(-FAC, join_style=2)
solids = list(cores)
zero = []
maxt = FAC
for w in lay['walls']:
    maxt = max(maxt, w['thickness'])
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        solids.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    else:
        zero.append(ls)
pieces = inner.difference(unary_union(solids))
pieces = [pieces] if pieces.geom_type=='Polygon' else list(pieces.geoms)
final = []
for p in pieces:
    subs=[p]
    for zl in zero:
        new=[]
        for q in subs:
            if q.intersects(zl):
                try: new.extend([g for g in split(q,zl).geoms if g.area>0.05])
                except Exception: new.append(q)
            else: new.append(q)
        subs=new
    final.extend(subs)

labels = lay['labels']
def lab_of(p):
    for l in labels:
        if p.contains(Point(l['at'])): return (l['type'], l.get('unit'))
    return None
nets=defaultdict(float); unused=0.0; cnt=defaultdict(lambda: defaultdict(int))
unlabelled=[]
for p in final:
    lb = lab_of(p)
    if lb is None:
        unused += p.area
        if p.area>0.2: unlabelled.append((round(p.area,2), tuple(round(x,2) for x in p.representative_point().coords[0])))
    else:
        ty,un = lb
        if un is not None:
            cnt[un][ty]+=1
            if ty!='balcony': nets[un]+=p.area
print('max wall/facade thickness', maxt, '(limit 0.45)')
print('coverage %.2f%% (need >=95)' % (100*(OUT.area-unused)/OUT.area))
print('unused', round(unused,2), unlabelled)
ok=True
for pr in inp['programme']:
    un=pr['unit_index']; t=pr['net_area']; n=nets[un]
    rooms=cnt[un]['bedroom']+cnt[un]['living']+0.5*cnt[un]['kitchen']
    d=100*(n-t)/t
    flag='' if abs(d)<=5 and abs(rooms-pr['rooms'])<0.01 else '  <-- CHECK'
    if flag: ok=False
    print('unit %d net %.2f / %d (%+.1f%%)  rooms %.1f / %.1f%s' % (un,n,t,d,rooms,pr['rooms'],flag))
# entrance per unit
ent=defaultdict(int)
for dr in lay['doors']:
    if dr['kind']=='entrance':
        P=Point(dr['at'])
        for dx,dy in [(0.4,0),(-0.4,0),(0,0.4),(0,-0.4)]:
            q=Point(dr['at'][0]+dx, dr['at'][1]+dy)
            for p in final:
                if p.contains(q):
                    lb=lab_of(p)
                    if lb and lb[1] is not None: ent[lb[1]]+=1
                    break
print('entrances per unit', dict(ent))
print('ALL OK' if ok and all(ent[u]>=1 for u in range(6)) else 'ISSUES')
