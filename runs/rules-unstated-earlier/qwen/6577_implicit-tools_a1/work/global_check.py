import json
from shapely.geometry import Polygon
from shapely.ops import unary_union
import check as C
import design as D

inp = json.load(open('/home/agent/work/input.json'))
ol = Polygon(inp['outline'])
inner = ol.buffer(-0.3)
cores = [Polygon(c['polygon']['exterior'], c['polygon']['holes']) for c in inp['cores']]
C.ol = ol
C.inner = inner
C.core_union = unary_union(cores)
C.facade_band = ol.difference(inner)

lay = json.load(open('/home/agent/work/layout.json'))
walls, labels, doors = lay['walls'], lay['labels'], lay['doors']
rep, lf, adj, faces = C.check(walls, labels, doors, verbose=False)
allok = True
for u in sorted(rep):
    r = rep[u]; rooms = {}
    for t, a in r['rooms']: rooms.setdefault(t, []).append(a)
    beds = rooms.get('bedroom', []); bath = rooms.get('bathroom', []); kit = rooms.get('kitchen', [])
    nb = len(beds); exp = 3 if u == 4 else 2
    dev = r['net'] - D.targets[u]
    issues = []
    if nb != exp: issues.append('count')
    if min(beds) < 9.9: issues.append('bed')
    if min(bath) < 3.4: issues.append('bath')
    if min(kit) < 3.9: issues.append('kit')
    if abs(dev) > 2.2: issues.append('net')
    if 'living' not in rooms: issues.append('noliving')
    if issues: allok = False
    print(f"u{u} net {r['net']:6.2f} dev {dev:+5.2f} beds {beds} bath {bath} kit {kit} {issues}")
idx_of = {}
for i, (f, lab) in enumerate(lf):
    if lab is not None: idx_of.setdefault(lab.get('unit'), []).append((i, lab['type']))
def reach(s):
    seen = {s}; st = [s]
    while st:
        x = st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
pub = [i for i, (f, lab) in enumerate(lf) if lab is not None and lab.get('unit') is None]
for unit in sorted([u for u in idx_of if u is not None]):
    rooms = idx_of[unit]; ent = [i for i, t in rooms if t == 'corridor']
    r = reach(ent[0] if ent else rooms[0][0])
    missing = [t for i, t in rooms if i not in r]
    if missing or not any(i in r for i in pub):
        print('CONN', unit, missing, 'pub', any(i in r for i in pub)); allok = False
print('public faces:', [round(lf[i][0].area, 2) for i in pub])
print('unlabeled>0.3:', [round(f.area, 2) for f, lab in lf if lab is None and f.area > 0.3])
# door-on-wall check
from shapely.geometry import LineString, Point
maxd = 0
for dr in doors:
    p = Point(dr['at'])
    d = min(LineString(w['path']).distance(p) for w in walls)
    maxd = max(maxd, d)
print('max door distance to wall centreline:', round(maxd, 4))
print('GLOBAL ALL OK' if allok else 'GLOBAL ISSUES')
