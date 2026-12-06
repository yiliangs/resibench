import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import DATA
from check import compute_rooms, wall_band

lay = json.load(open("layout.json"))
outline = DATA["outline"]; cores = DATA["cores"]
facade = lay["facade"]; walls = lay["walls"]; labels = lay["labels"]
poly = Polygon(outline)
interior = poly.buffer(-facade, join_style=2)
facade_band = poly.difference(interior)
core_polys = [Polygon(c["polygon"]) for c in cores]
parts = compute_rooms(outline, facade, walls, cores)

# label -> region
region_label = {}
for lab in labels:
    pt = Point(lab["at"])
    for i,p in enumerate(parts):
        if p.covers(pt): region_label[i]=lab; break

print("== DEMISING: unit rooms must not abut a core along a line ==")
bad=0
for i,p in enumerate(parts):
    lab = region_label.get(i)
    if not lab or lab.get("unit") is None: continue
    for c in core_polys:
        inter = p.boundary.intersection(c.boundary)
        L = inter.length if hasattr(inter,'length') else 0
        if L > 0.05:
            print(f"  FAIL: {lab['type']} u{lab['unit']} abuts core along {L:.3f} m"); bad+=1
print("  demising OK" if bad==0 else f"  {bad} problems")

print("== WALLS must not pass through core interior ==")
bad=0
for w in walls:
    if w["thickness"]<=0: continue
    b = wall_band(w["path"], w["thickness"])
    for c in core_polys:
        # wall band may overlap core (demising wall centred on core edge) - that's allowed.
        # but a wall cutting deep into core interior is suspicious; check centreline inside core
        ls = LineString(w["path"])
        inside = ls.intersection(c)
        if inside.length > 0.3:
            print(f"  NOTE wall centreline runs {inside.length:.2f} m inside a core (ok if demising)")
print("  checked")

print("== LABELS clear of wall/facade bands ==")
bands=[facade_band]+[wall_band(w["path"],w["thickness"]) for w in walls if w["thickness"]>0]
bad=0
for lab in labels:
    pt=Point(lab["at"])
    for b in bands:
        if b.covers(pt):
            print(f"  FAIL label in band: {lab}"); bad+=1; break
print("  labels OK" if bad==0 else f"  {bad} problems")

print("== CORES kept clear (no label/room inside core) ==")
bad=0
for i,p in enumerate(parts):
    for c in core_polys:
        if p.intersection(c).area > 0.01:
            print(f"  FAIL room overlaps core area {p.intersection(c).area:.3f}"); bad+=1
print("  cores OK" if bad==0 else f"  {bad} problems")

print("== facade band area / unused ==")
used=set(region_label)
unused=sum(p.area for i,p in enumerate(parts) if i not in used)
print(f"  unused floor = {unused:.3f} m2")
