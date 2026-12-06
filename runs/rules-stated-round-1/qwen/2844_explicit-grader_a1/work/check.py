import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from shapely.validation import explain_validity

def wallpoly(path, t):
    ls = LineString(path)
    if t <= 0:
        return ls.buffer(0.0005, cap_style=2, join_style=2)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def run(layout, data, verbose=True):
    O = Polygon(data['outline'])
    fac = layout['facade']
    inner = O.buffer(-fac, join_style=2, mitre_limit=10)
    band = O.difference(inner)
    solids = [band]
    for c in data['cores']:
        p = c['polygon']
        if isinstance(p, dict):
            solids.append(Polygon(p['exterior'], p['holes']))
        else:
            solids.append(Polygon(p))
    for w in layout['walls']:
        solids.append(wallpoly(w['path'], w['thickness']))
    S = unary_union(solids)
    free = O.difference(S)
    parts = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    parts = [p for p in parts if p.area > 1e-6]
    res = []
    for l in layout['labels']:
        pt = Point(l['at'])
        hit = [i for i,p in enumerate(parts) if p.contains(pt)]
        if len(hit)!=1:
            res.append((l, None, 0.0, len(hit)))
        else:
            res.append((l, hit[0], parts[hit[0]].area, 1))
    if verbose:
        tot = {}
        for l,i,a,n in res:
            u = l.get('unit','-')
            print(f"{l['type']:10s} u{u}  area={a:7.2f}  region={i} hits={n}")
            if u!='-' and l['type']!='balcony':
                tot[u] = tot.get(u,0)+a
        print('NET', {k:round(v,2) for k,v in sorted(tot.items())})
        for p in data['programme']:
            u=p['unit_index']; a=tot.get(u,0)
            print(f"unit {u}: target {p['net_area']} got {a:.2f} dev {100*(a/p['net_area']-1):+.1f}%")
        cov = unary_union([S]+[parts[i] for l,i,a,n in res if i is not None]).intersection(O).area
        print('coverage %.2f%%' % (100*cov/O.area))
        un = [ (i,round(p.area,3)) for i,p in enumerate(parts) if not any(i==r[1] for r in res)]
        print('unlabelled regions:', un)
        # region adjacency through doors
        print('--- doors ---')
        for d in layout['doors']:
            pt = Point(d['at'])
            # find wall direction
            best=None
            for w in layout['walls']:
                ls=LineString(w['path'])
                dd=ls.distance(pt)
                if dd<0.06 and (best is None or dd<best[0]):
                    best=(dd,w)
            if best is None:
                print('door not on wall', d); continue
            w=best[1]; ls=LineString(w['path'])
            s=ls.project(pt)
            a=ls.interpolate(max(0,s-0.05)); b=ls.interpolate(min(ls.length,s+0.05))
            dx,dy=b.x-a.x,b.y-a.y
            n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
            nx,ny=-dy,dx
            off=max(w['thickness'],0.02)/2+0.06
            sides=[]
            for sgn in (1,-1):
                q=Point(d['at'][0]+sgn*nx*off, d['at'][1]+sgn*ny*off)
                hh=[i for i,p in enumerate(parts) if p.contains(q)]
                sides.append(hh[0] if len(hh)==1 else None)
            names=[]
            for i in sides:
                nm=[f"{r[0]['type']}{r[0].get('unit','-')}" for r in res if r[1]==i]
                names.append(nm[0] if nm else ('?' if i is not None else 'WALL'))
            print(f"{d['kind']:9s} {d['at']} w{d['width']}  {names[0]} <-> {names[1]}")
    return res, parts

if __name__=='__main__':
    data=json.load(open('/home/agent/work/input.json'))
    layout=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
    run(layout,data)
