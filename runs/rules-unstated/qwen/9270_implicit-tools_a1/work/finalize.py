import json, math
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import layout
from geom import INPUT, outline, cores

doc = layout.make_json()
ua, cov, prob = layout.verify(doc, verbose=True)

# extra checks
f = doc["facade"]
facade_band = outline.difference(outline.buffer(-f, join_style=2))
bands = [LineString(w["path"]).buffer(w["thickness"]/2.0, cap_style=2, join_style=2)
         for w in doc["walls"] if w["thickness"] > 0]
zero_lines = [LineString(w["path"]).buffer(0.01, cap_style=2) for w in doc["walls"] if w["thickness"] == 0]
solid = unary_union([facade_band, unary_union(bands), unary_union(cores)] + zero_lines)
regions = [r for r in layout.components(outline.difference(solid)) if r.area > 0.05]
def reg_of(pt):
    for r in regions:
        if r.covers(Point(pt)):
            return r
    return None

print("\n=== extra checks ===")
# wall thickness limit
maxt = max([w["thickness"] for w in doc["walls"]] + [f])
print("max wall/facade thickness:", maxt, "(<=0.45)", "OK" if maxt <= 0.45 else "FAIL")

# doors on walls
for d in doc["doors"]:
    at = Point(d["at"])
    on = any(LineString(w["path"]).distance(at) < 0.03 for w in doc["walls"])
    if not on:
        print("DOOR OFF WALL:", d)
print("all doors on walls: checked")

# programme room counts + daylight
from collections import defaultdict
rooms_by_unit = defaultdict(list)
for lab in doc["labels"]:
    if "unit" in lab:
        r = reg_of(lab["at"])
        rooms_by_unit[lab["unit"]].append((lab["type"], r))
for u in range(INPUT["units"]):
    prog = INPUT["programme"][u]
    types = [t for t, r in rooms_by_unit[u]]
    nbed = types.count("bedroom"); nliv = types.count("living"); nkit = types.count("kitchen")
    nbath = types.count("bathroom")
    expect_rooms = prog["rooms"]
    got_rooms = nbed + nliv + 0.5 * nkit
    ok = abs(got_rooms - expect_rooms) < 0.01 and nbath >= 1
    print(f"unit {u}: {prog['rooms']}-room target -> bed={nbed} liv={nliv} kit={nkit} bath={nbath} "
          f"count={got_rooms} {'OK' if ok else 'FAIL'}")
    # daylight for living/bedroom
    for t, r in rooms_by_unit[u]:
        if t in ("living", "bedroom") and r is not None:
            contact = r.boundary.intersection(facade_band.boundary)
            clen = contact.length if hasattr(contact, "length") else 0
            if clen < 0.8:
                print(f"   DAYLIGHT WARN unit{u} {t}: facade contact {clen:.2f}m")

# min room area
for lab in doc["labels"]:
    if "unit" in lab and lab["type"] not in ("corridor", "storeroom"):
        r = reg_of(lab["at"])
        if r is not None and r.area < 4.0:
            print(f"   SMALL ROOM unit{lab['unit']} {lab['type']}: {r.area:.2f}")

print("\ncoverage:", round(cov*100, 2), "% problems:", prob)
if not prob and cov >= 0.95:
    with open("/home/agent/work/layout.json", "w") as fh:
        json.dump(doc, fh)
    print("WROTE layout.json")
else:
    print("NOT WRITTEN - fix problems")
