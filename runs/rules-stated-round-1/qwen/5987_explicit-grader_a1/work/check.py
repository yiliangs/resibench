import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity
import numpy as np

D = json.load(open('/home/agent/work/input.json'))
O = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]

def load(p='/home/agent/work/layout.json'):
    return json.load(open(p))

def convert(L):
    f = L['facade']
    inner = O.buffer(-f, join_style=2)
    facade = O.difference(inner)
    wallpolys = []
    segs = []   # (wall index, segment a,b, thickness)
    for i,wl in enumerate(L['walls']):
        t = wl['thickness']; path = [tuple(p) for p in wl['path']]
        ls = LineString(path)
        r = max(t/2.0, 0.004)
        wp = ls.buffer(r, cap_style=2, join_style=2)
        wallpolys.append((i,t,wp,ls))
        for a,b in zip(path[:-1],path[1:]):
            segs.append((i,a,b,t))
    # door openings
    openings = []
    for d in L['doors']:
        p = np.array(d['at'],float)
        best=None
        for i,a,b,t in segs:
            a=np.array(a,float); b=np.array(b,float)
            ab=b-a; L2=ab@ab
            tt=0 if L2==0 else max(0,min(1,(p-a)@ab/L2))
            q=a+tt*ab; dist=np.linalg.norm(p-q)
            if best is None or dist<best[0]: best=(dist,i,a,b,t,q)
        dist,i,a,b,t,q = best
        dirv=(b-a)/np.linalg.norm(b-a)
        n=np.array([-dirv[1],dirv[0]])
        hw=d['width']/2.0; ht=max(t/2.0,0.004)+0.03
        c=q
        pts=[c-dirv*hw-n*ht, c+dirv*hw-n*ht, c+dirv*hw+n*ht, c-dirv*hw+n*ht]
        openings.append((Polygon([tuple(x) for x in pts]), d, dist, i))
    opU = unary_union([o[0] for o in openings]) if openings else Polygon()
    wallU = unary_union([wp for _,_,wp,_ in wallpolys])
    coreU = unary_union(CORES)
    free = O.difference(unary_union([facade, wallU, coreU]))
    spaces = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>1e-6]
    return dict(facade=facade, wallU=wallU, coreU=coreU, free=free, spaces=spaces,
                wallpolys=wallpolys, openings=openings, inner=inner)

def report(L, verbose=True):
    C = convert(L)
    spaces = C['spaces']
    labels = L['labels']
    assign = {}
    for lb in labels:
        pt = Point(lb['at'])
        hits = [i for i,s in enumerate(spaces) if s.contains(pt)]
        if not hits:
            assign.setdefault('MISS',[]).append(lb)
        else:
            assign.setdefault(hits[0],[]).append(lb)
    rows=[]
    unclaimed=0.0
    for i,s in enumerate(spaces):
        ls = assign.get(i,[])
        if len(ls)==0:
            unclaimed += s.area
            if s.area>0.5: rows.append((round(s.area,2),'UNCLAIMED',None,tuple(round(x,2) for x in s.representative_point().coords[0])))
        elif len(ls)>1:
            rows.append((round(s.area,2),'MULTILABEL '+str([(l['type'],l.get('unit')) for l in ls]),None,None))
        else:
            rows.append((round(s.area,2),ls[0]['type'],ls[0].get('unit'),None))
    miss = assign.get('MISS',[])
    covered = O.area - unclaimed - sum(s.area for i,s in enumerate(spaces) if len(assign.get(i,[]))>1)
    if verbose:
        rows.sort(key=lambda r:(str(r[2]),r[1]))
        for r in rows: print(r)
        for m in miss: print('LABEL MISS', m, 'nearest space dist', min(s.distance(Point(m['at'])) for s in spaces))
        tot={}
        for i,s in enumerate(spaces):
            ls=assign.get(i,[])
            if len(ls)==1:
                u=ls[0].get('unit'); ty=ls[0]['type']
                if u is not None and ty!='balcony':
                    tot[u]=tot.get(u,0)+s.area
        print('unit net areas:', {k:round(v,2) for k,v in sorted(tot.items())})
        for p in D['programme']:
            u=p['unit_index']; a=tot.get(u,0); t=p['net_area']
            print(f"  unit {u}: {a:.2f} target {t} dev {100*(a-t)/t:+.1f}%  {'OK' if abs(a-t)<=0.1*t else 'FAIL'}")
        pub = sum(s.area for i,s in enumerate(spaces) if len(assign.get(i,[]))==1 and assign[i][0]['type']=='corridor' and assign[i][0].get('unit') is None)
        print('public corridor', round(pub,2), 'limit', round(0.087*D['plate_area'],2))
        print('unclaimed', round(unclaimed,2), 'coverage', round(100*(O.area-unclaimed)/O.area,2),'%')
        for o,d,dist,i in C['openings']:
            if dist>0.12: print('DOOR far from wall', d, round(dist,3))
    return C, spaces, assign, unclaimed

if __name__=='__main__':
    L=load(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json')
    report(L)
