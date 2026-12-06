import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, split
from shapely import get_parts
from frame import OUT, CORES, to_global, to_local

FAC = 0.3
P = Polygon(OUT)
INNER = P.buffer(-FAC, join_style=2)
CORE_POLYS = [Polygon(c) for _, c in CORES]
CORES_U = unary_union(CORE_POLYS)

def wall_poly(w):
    t = w['thickness']
    ls = LineString(w['path'])
    if t == 0:
        return None
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def build(walls, labels, doors):
    wpolys = [wall_poly(w) for w in walls if w['thickness'] > 0]
    wu = unary_union([w for w in wpolys if w]) if wpolys else Polygon()
    free = INNER.difference(CORES_U).difference(wu)
    comps = list(get_parts(free)) if free.geom_type=='MultiPolygon' else ([free] if not free.is_empty else [])
    comps = [c for c in comps if c.area > 1e-6]
    # assign labels
    assigned = {}
    for i,l in enumerate(labels):
        pt = Point(l['at'])
        for j,c in enumerate(comps):
            if c.contains(pt):
                assigned.setdefault(j, []).append(i)
                break
    return comps, assigned, wu

def report(walls, labels, doors, verbose=True):
    comps, assigned, wu = build(walls, labels, doors)
    facade_band = P.area - INNER.area
    labeled_area = 0; unlabeled = 0; unlabeled_list=[]
    unit_net = {}
    comp_info=[]
    for j,c in enumerate(comps):
        ls = assigned.get(j, [])
        if ls:
            l = labels[ls[0]]
            typ = l['type']; u = l.get('unit')
            labeled_area += c.area
            if typ != 'balcony' and u is not None:
                unit_net[u] = unit_net.get(u,0)+c.area
            comp_info.append((round(c.area,2), typ, u, [round(v,2) for v in (c.centroid.x,c.centroid.y)]))
        else:
            unlabeled += c.area
            if c.area>0.3: unlabeled_list.append((round(c.area,2),[round(v,2) for v in (c.centroid.x,c.centroid.y)]))
    covered = P.area - unlabeled
    if verbose:
        print('facade band', round(facade_band,2), 'wall area', round(wu.area,2))
        print('tiling covered %', round(100*covered/P.area,2), 'unused', round(unlabeled,2))
        print('unit nets:', {k:round(v,2) for k,v in sorted(unit_net.items())})
        print('corridor net', round(sum(c.area for j,c in enumerate(comps) if assigned.get(j) and labels[assigned[j][0]]['type']=='corridor' and 'unit' not in labels[assigned[j][0]]),2))
        print('components (area,type,unit,centroid):')
        for ci in sorted(comp_info, reverse=True): print('  ', ci)
        print('UNLABELED >0.3:', sorted(unlabeled_list, reverse=True))
        # labels not matched
        matched = set(i for v in assigned.values() for i in v)
        for i,l in enumerate(labels):
            if i not in matched: print('  LABEL NOT IN ANY FREE COMP:', l)
    return dict(unit_net=unit_net, covered=covered/P.area, unused=unlabeled, comps=comps, assigned=assigned)

def emit(walls, labels, doors, fname='/home/agent/work/layout.json'):
    def r(p): return [round(to_global(p)[0],2), round(to_global(p)[1],2)]
    out = {'facade': FAC,
           'walls': [{'path':[r(p) for p in w['path']], 'thickness':w['thickness']} for w in walls],
           'labels': [{'at':r(l['at']), 'type':l['type'], **({'unit':l['unit']} if 'unit' in l else {})} for l in labels],
           'doors': [{'at':r(d['at']), 'width':d['width'], 'kind':d['kind']} for d in doors]}
    json.dump(out, open(fname,'w'))
    return out
