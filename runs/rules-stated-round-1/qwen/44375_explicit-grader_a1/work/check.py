import json, math
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from convert import build
from geom import Loutline, Lcores, to_world
import plan

FACADE = 0.3
parts, assigned, conn = build(plan.W, plan.LB, plan.DR, verbose=False)
inner_face = Loutline.boundary.buffer(FACADE + 0.02)
prog = {p['unit_index']: p for p in json.load(open('input.json'))['programme']}

rooms = []
for i, p in enumerate(parts):
    lab = assigned[i]
    if lab is None:
        continue
    rooms.append((i, p, lab))

def mbr(p):
    r = p.minimum_rotated_rectangle
    xs = list(r.exterior.coords)
    sides = sorted(math.hypot(xs[k+1][0]-xs[k][0], xs[k+1][1]-xs[k][1]) for k in range(4))
    return sides[0], sides[2], r.area  # short, long, area

print('=== per-room checks ===')
units = {}
for i, p, lab in rooms:
    u = lab.get('unit'); t = lab['type']
    units.setdefault(u, []).append((i, p, lab))
    if t in ('bedroom', 'living'):
        s, l, ra = mbr(p)
        fac = p.boundary.intersection(inner_face).length
        flag = ''
        if p.area < 10: flag += ' AREA<10!'
        if s < 0.37*l: flag += ' PROP!'
        if fac < 1.0: flag += ' FACADE<1!'
        if fac*1.4 < p.area/10: flag += ' GLAZING!'
        print(f'  u{u} {t:8s} A={p.area:5.2f} mbr={s:.2f}x{l:.2f} fac={fac:.2f}{flag}')
    elif t == 'kitchen':
        s, l, ra = mbr(p)
        flag = ''
        if p.area < 3.2: flag += ' AREA<3.2!'
        if p.area/ra < 0.759: flag += ' FILL!'
        if l > 2*s: flag += ' LONG>2SHORT!'
        print(f'  u{u} kitchen  A={p.area:5.2f} mbr={s:.2f}x{l:.2f}{flag}')
    elif t == 'bathroom':
        s, l, ra = mbr(p)
        flag = ' AREA<1.2!' if p.area < 1.2 else ''
        print(f'  u{u} bathroom A={p.area:5.2f} short={s:.2f}{flag}')

print('=== per-unit checks ===')
for u in sorted(units):
    rs = units[u]
    beds = [p for i,p,l in rs if l['type']=='bedroom']
    livs = [p for i,p,l in rs if l['type']=='living']
    kits = [p for i,p,l in rs if l['type']=='kitchen']
    baths = [p for i,p,l in rs if l['type']=='bathroom']
    stores = [p for i,p,l in rs if l['type']=='storeroom']
    net = sum(p.area for i,p,l in rs if l['type']!='balcony')
    tgt = prog[u]['net_area']
    rc = len(beds)+len(livs)+0.5*len(kits)
    msg = []
    if abs(net/tgt-1) > 0.10: msg.append(f'NET {net:.2f} vs {tgt}!')
    if rc != prog[u]['rooms']: msg.append(f'ROOMCOUNT {rc}!')
    if not baths: msg.append('NOBATH!')
    if not kits: msg.append('NOKITCH!')
    if not livs: msg.append('NOLIVING!')
    if len(beds) >= 3 and len(baths) < 2: msg.append('BATHCOUNT!')
    if baths:
        sb = max(baths, key=lambda p:p.area)
        s,l,ra = mbr(sb)
        if s < 1.26: msg.append(f'BATHWIDTH {s:.2f}!')
    if stores and beds:
        if max(p.area for p in stores) > 0.72*min(p.area for p in beds): msg.append('STORESIZE!')
    if kits and livs:
        if max(p.area for p in kits) > max(p.area for p in livs): msg.append('KITCH>LIVING!')
    ent = [d for d in plan.DR if d['kind']=='entrance' and any(l.get('unit')==u for i,p,l in rs)]
    print(f'  unit {u}: net={net:.2f} ({100*(net/tgt-1):+.1f}%) rooms={rc} beds={len(beds)} baths={len(baths)} ' + (' '.join(msg) if msg else 'OK'))

print('=== connectivity ===')
# graph of regions per unit via doors
from collections import defaultdict, deque
adj = defaultdict(set)
for d,a,b,la,lb in conn:
    if a is None or b is None: continue
    if la is None or lb is None: continue
    if la.get('unit') == lb.get('unit') and la.get('unit') is not None:
        adj[a].add(b); adj[b].add(a)
for u in sorted(units):
    ids = [i for i,p,l in units[u]]
    # entrance region
    ent_reg = None
    for d,a,b,la,lb in conn:
        if d['kind']=='entrance':
            for side,l in ((a,la),(b,lb)):
                if l is not None and l.get('unit')==u:
                    ent_reg = side
    seen = set(); stack=[ent_reg] if ent_reg is not None else []
    while stack:
        x = stack.pop()
        if x in seen: continue
        seen.add(x)
        stack.extend(adj[x]-seen)
    missing = [i for i in ids if i not in seen]
    print(f'  unit {u}: entrance_region={ent_reg} unreachable={[ (i,assigned[i]["type"]) for i in missing]}')
