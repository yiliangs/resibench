import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely.validation import make_valid

OUTLINE = [[5.18, 11.64], [5.07, 11.64], [5.07, 11.65], [0.75, 11.63], [0.74, 11.94], [0.71, 18.91], [0.69, 22.97], [0.14, 22.97], [0.12, 26.89], [0.0, 26.89], [0.0, 27.21], [2.16, 27.22], [10.98, 27.27], [10.98, 27.26], [10.99, 27.26], [11.0, 26.47], [11.02, 21.83], [11.26, 21.84], [12.87, 21.84], [13.98, 21.85], [16.85, 21.86], [16.85, 21.55], [16.84, 21.55], [16.84, 19.83], [20.68, 19.85], [20.68, 19.87], [20.99, 19.87], [21.0, 19.15], [21.0, 17.86], [21.22, 17.86], [21.59, 17.87], [23.53, 17.88], [25.3, 17.88], [25.3, 17.77], [25.31, 15.86], [30.62, 15.89], [30.62, 15.92], [30.97, 15.92], [30.98, 12.83], [31.54, 12.83], [32.85, 12.84], [34.01, 12.84], [34.39, 12.85], [36.83, 12.86], [36.83, 12.73], [36.86, 12.73], [36.87, 10.85], [40.9, 10.87], [40.9, 10.86], [40.91, 10.86], [40.96, 2.14], [40.95, 2.14], [40.95, 2.13], [36.59, 2.11], [36.6, 0.13], [31.32, 0.11], [31.03, 0.1], [31.04, 0.0], [30.7, 0.0], [30.69, 2.26], [30.69, 3.16], [25.19, 3.13], [25.19, 4.25], [25.18, 5.07], [20.72, 5.05], [20.72, 5.4], [20.73, 5.4], [20.71, 9.58], [20.7, 10.46], [20.7, 11.06], [20.14, 11.06], [18.03, 11.05], [16.59, 11.04], [16.6, 9.21], [16.6, 9.06], [11.04, 9.04], [11.04, 8.93], [10.74, 8.93], [10.74, 10.12], [10.73, 11.11], [5.18, 11.08]]
CORES = [
    Polygon([[32.5, 8.45], [30.94, 8.44], [30.92, 12.52], [33.49, 12.53], [33.51, 8.44], [32.5, 8.44]]),
    Polygon([[12.56, 17.45], [10.99, 17.44], [10.97, 21.52], [13.51, 21.53], [13.53, 17.43], [12.56, 17.43]]),
]
OUT = Polygon(OUTLINE)
TARGET = {0:62, 1:61, 2:76, 3:98, 4:76}
ROOMS = {0:2.5, 1:2.5, 2:3.5, 3:4.5, 4:3.5}

def band(path, t):
    ls = LineString(path)
    if t <= 0:
        return ls.buffer(0.001, cap_style=2, join_style=2)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def check(layout, verbose=True):
    facade = layout['facade']
    usable = OUT.buffer(-facade, join_style=2, cap_style=3)
    bands = [band(w['path'], w['thickness']) for w in layout['walls']]
    lines = [usable.boundary] + [c.boundary for c in CORES] + [b.boundary for b in bands]
    merged = unary_union(lines)
    faces = list(polygonize(merged))
    assigned = []
    unused = []
    for f in faces:
        if f.area < 1e-6: continue
        rp = f.representative_point()
        if not usable.contains(rp): continue
        if any(c.contains(rp) for c in CORES): continue
        if any(b.contains(rp) for b in bands): continue
        # find label
        lab = None
        for L in layout['labels']:
            if f.contains(Point(L['at'])):
                lab = L; break
        if lab is None:
            unused.append((round(f.area,2), tuple(round(v,2) for v in rp.coords[0])))
        else:
            assigned.append((lab, f))
    # sum per unit
    sums = {}
    roomcount = {}
    for lab, f in assigned:
        u = lab.get('unit')
        sums[u] = sums.get(u,0)+f.area
        if u is not None:
            roomcount.setdefault(u, []).append((lab['type'], round(f.area,2)))
    if verbose:
        print("=== UNIT NET AREAS ===")
        for u in sorted(TARGET):
            got = sums.get(u,0)
            print(f"unit {u}: target {TARGET[u]:6.1f}  got {got:6.2f}  diff {got-TARGET[u]:+6.2f}")
            for t,a in sorted(roomcount.get(u,[]), key=lambda x:-x[1]):
                print(f"     {t:10s} {a:6.2f}")
        print("corridor area:", round(sums.get(None,0),2))
        print("UNUSED faces:", unused)
        # room convention check
        for u in sorted(ROOMS):
            types = [t for t,_ in roomcount.get(u,[])]
            val = types.count('living') + types.count('bedroom') + 0.5*types.count('kitchen') + types.count('dining')
            print(f"unit {u} room-value {val} (target {ROOMS[u]}) types={types}")
    return sums, assigned, unused

if __name__ == '__main__':
    layout = json.load(open(sys.argv[1]))
    check(layout)
