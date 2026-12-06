import json, sys
from geom import *
from shapely.ops import unary_union
from shapely.geometry import MultiPolygon, Polygon, Point, LineString
from shapely import STRtree

def wall_buffer(w):
    ls = LineString(w['path'])
    t = w['thickness']
    if t <= 0:
        return ls.buffer(0.0001, cap_style=2, join_style=2)  # hairline to separate
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def build(layout):
    fac = layout['facade']
    facade_band = OUTLINE.difference(OUTLINE.buffer(-fac))
    wbufs = [wall_buffer(w) for w in layout['walls']]
    cores_solid = [Polygon(c.exterior.coords) for c in CORES]
    solids = unary_union([facade_band] + wbufs + cores_solid)
    free = OUTLINE.difference(solids)
    polys = []
    def collect(g):
        if g.geom_type == 'Polygon': polys.append(g)
        elif g.geom_type in ('MultiPolygon','GeometryCollection'):
            for gg in g.geoms: collect(gg)
    collect(free)
    polys = [p for p in polys if p.area > 1e-6]
    return facade_band, wbufs, polys, solids

def evaluate(layout, verbose=True):
    facade_band, wbufs, polys, solids = build(layout)
    tree = STRtree(polys)
    # assign labels
    label_area = {}
    label_poly = {}
    unlabeled = []
    assigned = {}
    for lab in layout['labels']:
        pt = Point(lab['at'])
        idx = tree.query(pt)
        found = None
        for i in idx:
            if polys[i].covers(pt):
                found = i; break
        key = (lab['type'], lab.get('unit'))
        if found is None:
            if verbose: print('  !! label not in any space:', lab)
            continue
        if found in assigned and assigned[found]!=key:
            if verbose: print('  !! two labels in one space:', assigned[found], key)
        if found in assigned:
            continue
        assigned[found]=key
        label_area[key] = label_area.get(key,0)+polys[found].area
        label_poly.setdefault(key,[]).append(polys[found])
    for i,p in enumerate(polys):
        if i not in assigned and p.area>0.05:
            unlabeled.append(p)
    # unit nets
    nets = {}
    for (typ,unit),a in label_area.items():
        if unit is not None:
            nets[unit] = nets.get(unit,0)+a
    if verbose:
        print('=== spaces ===')
        for (typ,unit),a in sorted(label_area.items(), key=lambda x:(str(x[0][1]),x[0][0])):
            print(f'  unit={unit} {typ:10s} {a:7.2f}')
        print('=== unit nets ===')
        for u in sorted(nets):
            tgt = DATA['programme'][u]['net_area']
            print(f'  unit {u}: net={nets[u]:7.2f} target={tgt} diff={nets[u]-tgt:+.2f}')
        print('public corridor area:', round(label_area.get(('corridor',None),0),2))
        print('unlabeled spaces:', len(unlabeled), 'area', round(sum(p.area for p in unlabeled),2))
        for p in unlabeled:
            c=p.representative_point(); print('   unused', round(p.area,2), 'at', round(c.x,2),round(c.y,2))
    return dict(label_area=label_area, label_poly=label_poly, nets=nets, polys=polys,
                unlabeled=unlabeled, facade_band=facade_band, solids=solids, wbufs=wbufs)

if __name__=='__main__':
    layout = json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
    evaluate(layout)
