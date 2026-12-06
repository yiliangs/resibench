import json, math
from shapely.geometry import Point, LineString
from geo import *

lay = json.load(open('/home/agent/work/layout.json'))
polys, idx, areas, ua, adj, di = analyse(lay, verbose=False)
lab_of = {}
for k, (lab, i) in enumerate(zip(lay['labels'], idx)):
    lab_of[i] = lab
# open-plan adjacency (0-thickness walls): spaces on both sides
for w in lay['walls']:
    if w['thickness'] > 0: continue
    ls = LineString(w['path'])
    for d in (0.05,):
        for f in (0.3, 0.6):
            p = ls.interpolate(ls.length*f)
            eps=0.05
            a = ls.interpolate(max(0,ls.project(p)-eps)); b = ls.interpolate(min(ls.length,ls.project(p)+eps))
            dx,dy = b.x-a.x, b.y-a.y; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
            i = label_space(polys,(p.x+nx*0.03,p.y+ny*0.03)); j = label_space(polys,(p.x-nx*0.03,p.y-ny*0.03))
            if i is not None and j is not None:
                adj[i].add(j); adj[j].add(i)
# door graph with stair nodes
nodes = set(range(len(polys))) | {'stair0','stair1'}
g = {n:set() for n in nodes}
for i,js in adj.items():
    for j in js: g[i].add(j)
for d,(dd,i,j) in zip(lay['doors'], di):
    if i is None or j is None:
        # core side: identify which stair
        pt = Point(d['at'])
        sn = -1
        for ci,c in enumerate(CORES):
            if CORE_TYPES[ci]=='staircase':
                sn += 1
                if Polygon(c.exterior).distance(pt)<0.3:
                    other = i if i is not None else j
                    if other is not None:
                        g[other].add('stair%d'%sn); g['stair%d'%sn].add(other)
    else:
        g[i].add(j); g[j].add(i)
def reach(src):
    seen={src}; stack=[src]
    while stack:
        n=stack.pop()
        for m in g[n]:
            if m not in seen: seen.add(m); stack.append(m)
    return seen
cor_space = idx[0]
r = reach(cor_space)
print('corridor reaches stairs:', 'stair0' in r, 'stair1' in r)
prog = {p['unit_index']:p for p in INP['programme']}
ok=True
for u in range(6):
    labs = [(k,lab,i) for k,(lab,i) in enumerate(zip(lay['labels'],idx)) if lab.get('unit')==u]
    types = [lab['type'] for _,lab,_ in labs]
    nb = types.count('bedroom'); nl = types.count('living'); nk = types.count('kitchen')
    expect_b = int(prog[u]['rooms']-1.5)
    cnt_ok = (nb==expect_b and nl==1 and nk==1)
    # entrance
    ent = [ (i,j) for dd,i,j in di if dd['kind']=='entrance' and (lab_of.get(i,{}) or {}).get('unit')==u or (dd['kind']=='entrance' and (lab_of.get(j,{}) or {}).get('unit')==u) ]
    unit_spaces = {i for _,lab,i in labs}
    reach_u = set()
    for i,j in ent:
        start = i if i in unit_spaces else j
        reach_u |= reach(start)
    missing = unit_spaces - reach_u
    # facade contact for living/bedroom
    fac = []
    for k,lab,i in labs:
        if lab['type'] in ('living','bedroom'):
            if polys[i].distance(OUTLINE.exterior) > 0.35: fac.append(lab['type'])
    small = [(lab['type'],round(areas[k],1)) for k,lab,i in labs if lab['type']=='bedroom' and areas[k]<9]
    print(f"unit {u}: net {ua.get(u,0):.1f}/{prog[u]['net_area']} rooms_ok={cnt_ok} (bed {nb}/{expect_b}) unreachable={missing} no_facade={fac} small_bed={small}")
    if not cnt_ok or missing or fac: ok=False
print('ALL OK' if ok else 'ISSUES')
