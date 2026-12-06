import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
from frame import OUTLINE, CORES, to_local

CORES_SOLID = [Polygon(c.exterior) for c in CORES]

def load(path='/home/agent/work/layout.json'):
    return json.load(open(path))

def wall_poly(w):
    if w['thickness'] == 0:
        return None
    return LineString(w['path']).buffer(w['thickness']/2.0, cap_style=1, join_style=1)

def analyze(lay, verbose=True):
    fac = lay['facade']
    inner = OUTLINE.buffer(-fac, join_style=1)
    facade_band = OUTLINE.difference(inner)
    wps = [wall_poly(w) for w in lay['walls']]
    wps = [x for x in wps if x is not None]
    walls_u = unary_union(wps)
    cores_u = unary_union(CORES_SOLID)
    occupied = unary_union([facade_band, walls_u, cores_u])
    free = OUTLINE.difference(occupied)
    zero_lines = [LineString(w['path']) for w in lay['walls'] if w['thickness'] == 0]
    if zero_lines:
        node = unary_union([free.boundary] + zero_lines)
        faces = list(polygonize(node))
        spaces = [f for f in faces if f.area > 1e-6 and free.covers(f.representative_point())]
    else:
        spaces = [g for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if g.area > 1e-6]
    labels = lay['labels']
    matched = {}
    unmatched = []
    for lab in labels:
        p = Point(lab['at'])
        found = None
        for j, s in enumerate(spaces):
            if s.covers(p):
                found = j; break
        if found is None:
            unmatched.append(lab)
        else:
            if found in matched:
                print('DUPLICATE label in space', found, matched[found], lab)
            matched[found] = lab
    unlabeled = [j for j in range(len(spaces)) if j not in matched]
    net = {}
    types = {}
    for j, lab in matched.items():
        u = lab.get('unit'); t = lab['type']; a = spaces[j].area
        types.setdefault(u, []).append((t, round(a, 2)))
        if t != 'balcony':
            net[u] = net.get(u, 0) + a
    # door connectivity
    door_links = []
    core_nodes = [('core', i) for i in range(len(CORES_SOLID))]
    for d in lay['doors']:
        disk = Point(d['at']).buffer(d['width']/2.0)
        touched = [j for j, s in enumerate(spaces) if s.intersection(disk).area > 0.03]
        tc = [core_nodes[i] for i, c in enumerate(CORES_SOLID) if c.intersection(disk).area > 0.03]
        door_links.append((d, touched, tc))
        if len(touched) + len(tc) < 2 and verbose:
            print('  DOOR connects <2 spaces:', d, touched)
    # open adjacency (shared boundary)
    adj = {j: set() for j in range(len(spaces))}
    for cn in core_nodes:
        adj[cn] = set()
    for a in range(len(spaces)):
        for b in range(a+1, len(spaces)):
            sh = spaces[a].boundary.intersection(spaces[b].boundary)
            if sh.length > 0.25:
                adj[a].add(b); adj[b].add(a)
    for d, touched, tc in door_links:
        nodes = touched + tc
        for a in nodes:
            for b in nodes:
                if a != b:
                    adj[a].add(b); adj[b].add(a)
    # reachability from public corridor
    pub = [j for j, l in matched.items() if l['type'] == 'corridor' and l.get('unit') is None]
    seen = set(pub)
    stack = list(pub)
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    unreachable = [matched[j] for j in matched if j not in seen]
    covered = unary_union([occupied] + [spaces[j] for j in matched]).intersection(OUTLINE)
    coverage = covered.area / OUTLINE.area
    if verbose:
        print('spaces:', len(spaces), 'labels:', len(labels), 'unmatched:', len(unmatched), 'unlabeled:', len(unlabeled))
        for l in unmatched: print('  UNMATCHED', l)
        for j in unlabeled:
            c = spaces[j].centroid
            print('  UNLABELED area=%.3f local (%.2f, %.2f)' % (spaces[j].area, *to_local((c.x, c.y))))
        prog = {p['unit_index']: p for p in json.load(open('/home/agent/work/input.json'))['programme']}
        for u in sorted(net, key=lambda x: (x is None, x)):
            tgt = prog[u]['net_area'] if u is not None else None
            line = 'unit %s net=%.2f' % (u, net[u])
            if tgt: line += ' target %s diff %+.2f' % (tgt, net[u]-tgt)
            print(line)
            print('   ', sorted(types.get(u, [])))
        print('coverage %.4f' % coverage)
        if unreachable:
            print('UNREACHABLE spaces:', unreachable)
        for d in lay['doors']:
            p = Point(d['at'])
            on = any(LineString(w['path']).distance(p) <= max(w['thickness']/2, 0.01)+0.005 for w in lay['walls'])
            if not on:
                print('  DOOR not on wall:', d)
    return net, coverage

if __name__ == '__main__':
    analyze(load(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json'))
