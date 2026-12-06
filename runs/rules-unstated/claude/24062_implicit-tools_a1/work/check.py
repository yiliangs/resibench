import sys, json, math
sys.path.insert(0,'/home/agent/work')
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

def analyze(F, walls, labels, doors, png='plan.png', world=False):
    out = Polygon(OUT) if not world else Polygon(d['outline'])
    cores = [Polygon(P) for t,P in CORES] if not world else [Polygon(k['polygon']) for k in d['cores']]
    inner = out.buffer(-F, join_style=2)
    wl = []
    for w in walls:
        t = max(w['thickness'], 0.002)
        wl.append(LineString(w['path']).buffer(t/2, cap_style=2, join_style=2))
    W = unary_union(wl)
    free = inner.difference(W).difference(unary_union(cores))
    comps = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res = {}
    fig, ax = plt.subplots(figsize=(10,16))
    ax.fill(*out.exterior.xy, color='#ddd')
    ax.fill(*inner.exterior.xy, color='white')
    for c in cores: ax.fill(*c.exterior.xy, color='#888')
    for g in (W.geoms if W.geom_type=='MultiPolygon' else [W]): ax.fill(*g.exterior.xy, color='k')
    used=set(); tot={}
    cols={'living':'#fc8','kitchen':'#f88','bedroom':'#8cf','bathroom':'#8fc','corridor':'#ffc','storeroom':'#ccc','dining':'#fa8','balcony':'#cfc'}
    for L in labels:
        p = Point(L['at'])
        hit = [i for i,c in enumerate(comps) if c.contains(p)]
        if not hit: print('LABEL MISS', L); continue
        i = hit[0]
        if i in used: print('DUP LABEL', L)
        used.add(i)
        c = comps[i]
        key = L.get('unit','pub')
        tot.setdefault(key,0); tot[key]+=c.area
        mrr = c.minimum_rotated_rectangle
        xs,ys = mrr.exterior.xy
        e=[math.dist((xs[k],ys[k]),(xs[k+1],ys[k+1])) for k in range(2)]
        ax.fill(*c.exterior.xy, color=cols[L['type']], alpha=.8)
        ax.text(*L['at'], f"{L['type'][:4]}{L.get('unit','')}\n{c.area:.1f}\n{min(e):.2f}x{max(e):.2f}", fontsize=7, ha='center', va='center')
        print(f"{L['type']:10s} u{key} area {c.area:6.2f} dims {min(e):.2f}x{max(e):.2f}")
    for i,c in enumerate(comps):
        if i not in used and c.area>0.05:
            print('UNLABELED', round(c.area,2), c.representative_point().coords[0])
            ax.fill(*c.exterior.xy, color='red', alpha=.5)
    for dd in doors:
        ax.plot(*dd['at'],'o', color='m' if dd['kind']=='room' else 'r', ms=5)
    print({k:round(v,1) for k,v in tot.items()})
    cov = (out.area - sum(comps[i].area for i in range(len(comps)) if i not in used))/out.area
    print('coverage', round(cov,4))
    ax.set_aspect('equal'); ax.grid(True, lw=.3)
    if not world: ax.set_xticks(range(0,19)); ax.set_yticks(range(0,30))
    plt.savefig(png, dpi=90, bbox_inches='tight')
