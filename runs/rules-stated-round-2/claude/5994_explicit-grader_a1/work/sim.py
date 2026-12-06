from lib import *
from shapely.ops import polygonize
def clipwall(path, f):
    L=LineString(path)
    inner=OUT.buffer(-f/2, join_style=2)
    g=L.intersection(inner)
    if g.is_empty: return []
    if g.geom_type=='LineString': return [list(g.coords)]
    return [list(x.coords) for x in g.geoms if x.length>0.01]
def simulate(f, walls, labels):
    inner=OUT.buffer(-f, join_style=2)
    wg=[]
    for w in walls:
        for p in w['path_c']:
            if w['t']>0: wg.append(LineString(p).buffer(w['t']/2, cap_style=3, join_style=2))
    W=unary_union(wg) if wg else Polygon()
    cores=unary_union([c for t,c in CORES])
    free=inner.difference(W).difference(cores)
    # zero walls split
    zl=[LineString(p) for w in walls if w['t']==0 for p in w['path_c']]
    if zl:
        cut=unary_union(zl).buffer(0.002,cap_style=3)
        fr=free.difference(cut)
        pieces=list(fr.geoms) if fr.geom_type=='MultiPolygon' else [fr]
    else:
        pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    rooms=[]
    used=set()
    for lb in labels:
        P=Point(lb['at'])
        hit=[i for i,g in enumerate(pieces) if g.contains(P)]
        if not hit: print('LABEL MISS',lb); continue
        i=hit[0]
        if i in used: print('DUP LABEL',lb)
        used.add(i)
        rooms.append((lb,pieces[i]))
    unl=[pieces[i] for i in range(len(pieces)) if i not in used]
    return rooms,unl,W
