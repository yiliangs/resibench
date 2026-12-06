import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon, GeometryCollection
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
from shapely.prepared import prep
from geom import (P, CORES, Pr, CORESr, rot, unrot, PROGRAMME, STAIRr, SHAFTr)

FACADE = 0.3

def wall_band_rot(path, t):
    ls = LineString(path)
    if t == 0:
        return ls.buffer(0.0001)  # negligible; zero-thickness handled separately
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def compute(walls_rot, labels_rot, doors_rot, verbose=True):
    # walls_rot: list of (path, thickness)
    # Build subtractive bands in rotated frame
    interior = Pr.buffer(-FACADE)
    bands = []
    zero_lines = []
    for path,t in walls_rot:
        if t==0:
            zero_lines.append(LineString(path))
        else:
            bands.append(wall_band_rot(path,t))
    wall_union = unary_union(bands) if bands else Polygon()
    # cores
    avail = interior.difference(CORESr).difference(wall_union)
    # split by zero-thickness lines
    if zero_lines:
        avail = split(avail, unary_union(zero_lines))
    polys = []
    def collect(g):
        if g.geom_type=='Polygon': polys.append(g)
        elif g.geom_type in ('MultiPolygon','GeometryCollection'):
            for gg in g.geoms: collect(gg)
    collect(avail)
    # assign labels
    preps = [(prep(p),p) for p in polys]
    cells = []
    for p in polys:
        lab = None
        for L in labels_rot:
            pt = Point(L['at'])
            if p.covers(pt):
                lab = L; break
        cells.append((p,lab))
    # areas per unit
    unit_area = {u['unit_index']:0.0 for u in PROGRAMME}
    corridor_area = 0.0
    unlabeled = []
    for p,lab in cells:
        if lab is None:
            unlabeled.append(p)
        elif lab['type']=='corridor' and lab.get('unit') is None:
            corridor_area += p.area
        else:
            unit_area[lab['unit']] += p.area
    labeled_area = sum(p.area for p,lab in cells if lab is not None)
    covered = labeled_area + CORESr.area + wall_union.area + (Pr.area-interior.area)
    coverage = covered / Pr.area
    if verbose:
        print('=== cells ===')
        for p,lab in sorted(cells,key=lambda c:-c[0].area):
            c=p.representative_point()
            tag = (lab['type']+(' u'+str(lab['unit']) if lab.get('unit') is not None else ' public')) if lab else 'UNLABELED'
            print(f'{p.area:7.2f}  {tag:20s} centroid~({c.x:6.2f},{c.y:6.2f}) bounds({p.bounds[0]:.2f},{p.bounds[1]:.2f},{p.bounds[2]:.2f},{p.bounds[3]:.2f})')
        print('=== unit net areas ===')
        for u in PROGRAMME:
            i=u['unit_index']; print(f"unit {i} ({u['rooms']}rm target {u['net_area']}): {unit_area[i]:.2f}  diff {unit_area[i]-u['net_area']:+.2f}")
        print(f'public corridor: {corridor_area:.2f}')
        print(f'unlabeled: {sum(p.area for p in unlabeled):.2f} in {len(unlabeled)} cells')
        print(f'coverage: {coverage*100:.2f}%')
    return cells, unit_area, corridor_area, coverage, unlabeled

def to_orig(walls_rot, labels_rot, doors_rot):
    walls=[]
    for path,t in walls_rot:
        walls.append({"path":[[round(x,2),round(y,2)] for x,y in (unrot(p) for p in path)],"thickness":t})
    labels=[]
    for L in labels_rot:
        x,y = unrot(L['at'])
        d={"at":[round(x,2),round(y,2)],"type":L['type']}
        if L.get('unit') is not None: d["unit"]=L['unit']
        labels.append(d)
    doors=[]
    for D in doors_rot:
        x,y = unrot(D['at'])
        doors.append({"at":[round(x,2),round(y,2)],"width":D['width'],"kind":D['kind']})
    return {"facade":FACADE,"walls":walls,"labels":labels,"doors":doors}
