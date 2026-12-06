import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize

d = json.load(open('layout.json'))
inp = json.load(open('input.json'))
OUT = Polygon(inp['outline'])
FAC = d['facade']
INNER = OUT.buffer(-FAC, join_style=2)
CORES = [Polygon(c['polygon']) for c in inp['cores']]
CORE_U = unary_union(CORES)

def band(pts, t):
    return LineString(pts).buffer(t/2, cap_style=2, join_style=2)

WU = unary_union([band(w['path'], w['thickness']) for w in d['walls'] if w['thickness'] > 0])
free = INNER.difference(CORE_U).difference(WU)
zeros = [LineString(w['path']) for w in d['walls'] if w['thickness'] == 0]
comps = [g for g in polygonize(unary_union([free.boundary] + zeros)) if free.contains(g.representative_point())]

# labels clear of walls/facade
bad = []
for lab in d['labels']:
    p = Point(lab['at'])
    if not INNER.contains(p) or WU.contains(p) or CORE_U.contains(p):
        bad.append(lab)
print('labels inside wall/core/facade:', bad)

def cell(p):
    for c in comps:
        if c.contains(Point(p)):
            return c
    return None

seen = {}
unit_rooms = {}
for lab in d['labels']:
    c = cell(lab['at'])
    if c is None:
        print('NO CELL', lab); continue
    if id(c) in seen:
        continue
    seen[id(c)] = c
    u = lab.get('unit')
    unit_rooms.setdefault(u, []).append((lab['type'], round(c.area, 2)))

tgt = {p['unit_index']: p for p in inp['programme']}
print('--- units ---')
for u in sorted(k for k in unit_rooms if k is not None):
    rooms = unit_rooms[u]
    net = round(sum(a for _, a in rooms), 1)
    beds = sum(1 for t, _ in rooms if t == 'bedroom')
    liv = sum(1 for t, _ in rooms if t == 'living')
    kit = sum(1 for t, _ in rooms if t == 'kitchen')
    bath = sum(1 for t, _ in rooms if t == 'bathroom')
    conv = beds + liv + 0.5 * kit
    t = tgt[u]
    print(f"unit {u}: net {net} (target {t['net_area']}, {round(100*(net-t['net_area'])/t['net_area'],1)}%), "
          f"rooms conv {conv} (target {t['rooms']}), beds {beds} living {liv} kitchen {kit} bath {bath}")
print('public corridor cells:', len(unit_rooms.get(None, [])), 'area', round(sum(a for _, a in unit_rooms.get(None, [])), 1))

unlab = sum(c.area for c in comps if id(c) not in seen)
print('coverage', round((OUT.area - unlab) / OUT.area * 100, 2), '%  unused', round(unlab, 2))
print('max wall thickness', max(w['thickness'] for w in d['walls']), 'facade', FAC)
# coord decimals
import re
mx = 0
for w in d['walls']:
    for p in w['path']:
        for v in p:
            mx = max(mx, len(str(v).split('.')[-1]) if '.' in str(v) else 0)
print('max coord decimals', mx)
