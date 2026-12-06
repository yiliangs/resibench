import json, math, sys
sys.path.insert(0,'/home/agent/work')
from rot import fw, bw
from inp import outline, cores
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
FAC=0.4
def run(spec, out=None, verbose=True):
    O=Polygon([fw(p) for p in outline])
    band=O.difference(O.buffer(-FAC,join_style=2))
    ws=[LineString(w['path']).buffer(w['t']/2,cap_style=2,join_style=2) if w['t']>0 else LineString(w['path']).buffer(0.001,cap_style=2) for w in spec['walls']]
    C=[Polygon([fw(p) for p in c['polygon']]) for c in cores]
    solid=unary_union([band]+ws+C)
    free=O.difference(solid)
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res={}
    used=set()
    for L in spec['labels']:
        pt=Point(L['at'])
        hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        if not hit: print('LABEL MISS',L); continue
        i=hit[0]
        if i in used: print('DUP LABEL',L)
        used.add(i)
        res.setdefault(L.get('unit','pub'),[]).append((L['type'],round(polys[i].area,2)))
    for i,p in enumerate(polys):
        if i not in used and p.area>0.05: print('UNLABELLED',round(p.area,2),p.representative_point())
    if verbose:
        for k,v in res.items():
            print(k, round(sum(a for _,a in v),1), v)
        cov=(O.area-sum(p.area for i,p in enumerate(polys) if i not in used))/O.area
        print('coverage',round(cov,3))
    return polys
def export(spec, fn):
    def r(p): q=bw(p); return [round(q[0],2),round(q[1],2)]
    o={"facade":FAC,
       "walls":[{"path":[r(p) for p in w['path']],"thickness":w['t']} for w in spec['walls']],
       "labels":[dict({"at":r(L['at']),"type":L['type']},**({"unit":L['unit']} if 'unit' in L else {})) for L in spec['labels']],
       "doors":[{"at":r(d['at']),"width":d['w'],"kind":d['k']} for d in spec['doors']]}
    json.dump(o,open(fn,'w'))
