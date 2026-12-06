import json, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

def load(p='/home/agent/work/input.json'):
    return json.load(open(p))

def build_faces(layout, data):
    outline = Polygon(data['outline'])
    facade = layout['facade']
    inner = outline.buffer(-facade, join_style=2)
    cores = [Polygon(c['polygon']) for c in data['cores']]
    wallpolys = []
    for w in layout['walls']:
        t = w['thickness']
        if t <= 0:
            continue
        ls = LineString(w['path'])
        wallpolys.append(ls.buffer(t/2.0, cap_style=2, join_style=2))
    walls_u = unary_union(wallpolys) if wallpolys else Polygon()
    # zero-thickness walls act as separators (lines) for polygonize
    zero_lines = [LineString(w['path']) for w in layout['walls'] if w['thickness'] <= 0]
    free = inner.difference(walls_u).difference(unary_union(cores))
    # split free by zero lines
    if zero_lines:
        ml = unary_union(zero_lines)
        free = free.difference(ml.buffer(1e-7))
    faces = []
    geoms = free.geoms if free.geom_type=='MultiPolygon' else [free]
    for g in geoms:
        if g.area > 0.05:
            faces.append(g)
    return faces, inner, cores, walls_u

def assign(faces, layout):
    res = []
    for f in faces:
        lab = None
        for L in layout['labels']:
            if f.contains(Point(L['at'])):
                lab = L; break
        res.append((f, lab))
    return res

def report(layout, data):
    faces, inner, cores, walls_u = build_faces(layout, data)
    res = assign(faces, layout)
    units = {}
    unused = 0.0
    unlabeled = []
    for f, lab in res:
        if lab is None:
            unused += f.area; unlabeled.append((round(f.area,2), f.centroid.x, f.centroid.y)); continue
        if lab['type']=='corridor' and 'unit' not in lab:
            print('PUBLIC corridor area', round(f.area,2), 'at', round(f.centroid.x,2), round(f.centroid.y,2))
            continue
        u = lab.get('unit')
        units.setdefault(u, []).append((lab['type'], round(f.area,2)))
    print('--- per unit ---')
    prog = {p['unit_index']:p for p in data['programme']}
    for u in sorted(units):
        rooms = units[u]
        net = sum(a for t,a in rooms if t!='balcony')
        nrooms = sum(1 for t,a in rooms if t in ('living','bedroom')) + 0.5*sum(1 for t,a in rooms if t=='kitchen')
        tgt = prog[u]['net_area']; tr = prog[u]['rooms']
        print(f'unit {u}: net={net:.2f} (target {tgt}, dev {100*(net-tgt)/tgt:+.1f}%) rooms={nrooms} (target {tr})')
        for t,a in sorted(rooms): print('   ', t, a)
    print('UNUSED total', round(unused,2))
    for a,x,y in sorted(unlabeled, reverse=True): print('   unused', a, round(x,2), round(y,2))
    # label sanity: each label inside exactly one face
    for L in layout['labels']:
        cnt = sum(1 for f in faces if f.contains(Point(L['at'])))
        if cnt!=1: print('LABEL PROBLEM', L, 'faces', cnt)
    return res

if __name__=='__main__':
    data = load()
    layout = json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
    report(layout, data)
