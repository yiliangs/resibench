import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

TH = math.radians(25.03)
U = np.array([math.cos(TH), math.sin(TH)])
V = np.array([-math.sin(TH), math.cos(TH)])

def uv2xy(p):
    p = np.array(p, float)
    return [float(p[0]*U[0]+p[1]*V[0]), float(p[0]*U[1]+p[1]*V[1])]
def xy2uv(p):
    p = np.array(p, float)
    return [float(p@U), float(p@V)]

OUTLINE = [[2.4, 9.56], [5.73, 11.38], [7.64, 12.42], [9.86, 13.64], [10.8, 14.15], [10.79, 14.18], [12.79, 15.11], [14.17, 15.75], [17.48, 17.3], [19.17, 18.09], [25.63, 21.1], [26.77, 21.63], [27.64, 22.04], [30.58, 23.41], [30.76, 23.01], [31.91, 23.55], [32.54, 23.84], [36.16, 16.09], [34.39, 15.26], [34.57, 14.88], [18.46, 7.36], [16.94, 6.65], [14.85, 5.68], [14.88, 5.63], [13.95, 5.12], [6.41, 1.0], [6.18, 1.43], [3.57, 0.0], [0.0, 7.64], [2.65, 9.09]]
CORES = [{"type": "shaft", "polygon": [[10.84, 13.67], [11.0, 13.76], [11.19, 13.35], [11.02, 13.27]]}, {"type": "shaft", "polygon": [[14.59, 6.04], [14.61, 6.01], [14.54, 5.98], [13.75, 7.68], [13.82, 7.71], [14.6, 6.05]]}, {"type": "shaft", "polygon": [[7.03, 11.59], [7.23, 11.17], [6.95, 11.03], [6.73, 11.43]]}, {"type": "staircase", "polygon": [[13.54, 14.97], [17.15, 7.24], [14.85, 6.16], [11.24, 13.9]]}, {"type": "shaft", "polygon": [[16.59, 9.25], [17.46, 7.38], [17.4, 7.35], [16.52, 9.22]]}, {"type": "shaft", "polygon": [[27.01, 21.26], [27.2, 20.84], [26.82, 20.66], [26.63, 21.08]]}, {"type": "shaft", "polygon": [[19.78, 15.86], [19.85, 15.71], [19.32, 15.47], [19.25, 15.61]]}, {"type": "shaft", "polygon": [[16.79, 14.36], [19.14, 15.46], [19.17, 15.39], [16.82, 14.3]]}, {"type": "shaft", "polygon": [[18.48, 17.28], [18.54, 17.31], [19.26, 15.76], [19.2, 15.73]]}]

outline_poly = Polygon(OUTLINE)
core_polys = [Polygon(c['polygon']) for c in CORES]
cores_union = unary_union(core_polys)

def predict(facade, walls_uv, labels_uv, doors_uv, verbose=True):
    """walls_uv: list of (path_uv, thickness). labels_uv: (point_uv,type,unit). doors_uv: (point_uv,width,kind)."""
    inner = outline_poly.buffer(-facade, join_style=2)
    wall_polys = []
    for path, t in walls_uv:
        if t <= 0:
            continue
        ls = LineString([uv2xy(p) for p in path])
        wall_polys.append(ls.buffer(t/2.0, cap_style=2, join_style=2))
    walls_union = unary_union(wall_polys) if wall_polys else Polygon()
    avail = inner.difference(walls_union).difference(cores_union)
    # connected components
    comps = []
    if avail.geom_type == 'Polygon':
        comps = [avail]
    elif avail.geom_type == 'MultiPolygon':
        comps = list(avail.geoms)
    # assign labels
    rooms = []
    for c in comps:
        if c.area < 0.05:
            continue
        lab = None
        for (pt, typ, unit) in labels_uv:
            if c.contains(Point(uv2xy(pt))):
                lab = (typ, unit); break
        rooms.append((c, lab))
    # report
    unit_areas = {}
    unlabeled = 0.0
    if verbose:
        print('=== predicted rooms ===')
    for c, lab in sorted(rooms, key=lambda r: -r[0].area):
        cu = xy2uv(c.representative_point().coords[0])
        if lab is None:
            unlabeled += c.area
            if verbose: print(f'  UNLABELED area {c.area:6.2f} at uv~({cu[0]:.2f},{cu[1]:.2f})')
        else:
            typ, unit = lab
            if verbose: print(f'  {typ:10s} u{unit} area {c.area:6.2f} at uv~({cu[0]:.2f},{cu[1]:.2f})')
            if typ != 'balcony':
                unit_areas[unit] = unit_areas.get(unit, 0)+c.area
    if verbose:
        print('net per unit:', {k: round(v,2) for k,v in unit_areas.items()})
        print('unlabeled area:', round(unlabeled,2))
        covered = inner.area - unlabeled  # approx
        print('outline area', round(outline_poly.area,2))
    return rooms, unit_areas, unlabeled, avail

def emit(facade, walls_uv, labels_uv, doors_uv, path='/home/agent/work/layout.json'):
    walls = [{"path": [[round(x,2) for x in uv2xy(p)] for p in path], "thickness": t} for path,t in walls_uv]
    labels = []
    for pt,typ,unit in labels_uv:
        xy = [round(x,2) for x in uv2xy(pt)]
        d = {"at": xy, "type": typ}
        if unit is not None: d["unit"] = unit
        labels.append(d)
    doors = [{"at": [round(x,2) for x in uv2xy(pt)], "width": w, "kind": k} for pt,w,k in doors_uv]
    obj = {"facade": facade, "walls": walls, "labels": labels, "doors": doors}
    json.dump(obj, open(path,'w'))
    return obj
