import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])

dx, dy = 23.44-18.34, 17.95-5.08
L = math.hypot(dx,dy); ux, uy = dx/L, dy/L
def rot(p): x,y=p; return (x*ux+y*uy, -x*uy+y*ux)
def inv(p): s,t=p; return (s*ux-t*uy, s*uy+t*ux)
def R(p): return tuple(round(v,2) for v in inv(p))

FACADE = 0.3
walls_rot = [
    # demising unit0 | hall (jog) and unit0 | unit1 bed2
    ([(11.4,-4.04),(11.4,-8.51),(12.2,-8.51),(12.2,-15.18)], 0.2),
    # hall north wall (hall strip | unit0 dining corner)
    ([(11.4,-4.04),(13.55,-4.04)], 0.2),
    # core wall hall side: landing west/north, flight west, gaps, elev west, shaft west
    ([(13.56,-3.94),(13.56,-8.51),(14.43,-8.51),(14.43,-10.63),(14.82,-10.63),(14.82,-12.53)], 0.2),
    # stair west face lower bit (dining corner | stair)
    ([(13.73,-4.04),(13.73,-3.15)], 0.2),
    # hall south wall (jog) + shaft south
    ([(12.2,-12.2),(14.71,-12.2),(14.71,-12.53),(16.51,-12.53)], 0.2),
    # core east wall (stair/elev/shaft | unit1)
    ([(16.57,-3.17),(16.54,-8.41),(16.51,-10.64),(16.49,-12.53)], 0.2),
    # unit1 bed2 east wall
    ([(16.55,-12.53),(16.55,-15.18)], 0.2),
    # ---- unit 0 internal ----
    ([(8.8,-14.17),(8.8,-2.95)], 0.12),
    ([(5.7,-8.2),(12.2,-8.2)], 0.12),
    ([(8.8,-10.4),(12.2,-10.4)], 0.12),
    ([(10.2,-14.17),(10.2,-10.4)], 0.12),
    ([(5.7,-2.95),(8.8,-2.95)], 0.12),
    ([(8.8,-2.95),(8.8,2.47)], 0.12),
    ([(5.7,0.6),(8.8,0.6)], 0.12),
    ([(8.8,-2.95),(14.0,-2.95)], 0.0),           # dining | living open
    # ---- unit 1 internal ----
    ([(17.95,-15.18),(17.95,-6.2)], 0.12),       # hall | bed1/bath/WC/storage
    ([(17.95,-10.2),(22.0,-10.2)], 0.12),        # bed1 | bath/WC/storage
    ([(17.95,-8.4),(19.5,-8.4)], 0.12),          # WC | bath
    ([(19.5,-10.2),(19.5,-8.4)], 0.12),          # WC | bath
    ([(20.6,-10.2),(20.6,-6.2)], 0.12),          # bath | storage
    ([(17.95,-6.2),(22.0,-6.2)], 0.12),          # bath/storage | corridor
    ([(16.55,-4.4),(22.0,-4.4)], 0.12),          # hall/corridor | living strip
    ([(22.0,-15.18),(22.0,-6.2)], 0.12),         # west rooms | kitchen/dining/living
    ([(22.0,-6.2),(22.0,-4.4)], 0.0),            # corridor | living open
    ([(22.0,-8.0),(24.9,-8.0)], 0.0),            # living | dining open
    ([(22.0,-12.2),(26.35,-12.2)], 0.0),         # dining | kitchen open
]

labels_rot = [
    ((13.4,-10.5), 'corridor', None),
    ((7.2,-11.2), 'bedroom', 0),
    ((7.2,-5.5), 'bedroom', 0),
    ((10.5,-9.3), 'corridor', 0),
    ((11.85,-13.5), 'bathroom', 0),
    ((9.5,-13.2), 'storeroom', 0),
    ((10.3,-5.5), 'dining', 0),
    ((11.3,0.0), 'living', 0),
    ((7.2,-1.2), 'kitchen', 0),
    ((7.2,1.5), 'storeroom', 0),
    ((17.2,-5.2), 'corridor', 1),
    ((18.7,-9.3), 'bathroom', 1),      # WC
    ((14.3,-13.9), 'bedroom', 1),
    ((20.1,-12.7), 'bedroom', 1),
    ((20.0,-7.3), 'bathroom', 1),
    ((21.3,-8.2), 'storeroom', 1),
    ((24.2,-5.4), 'living', 1),
    ((23.5,-10.0), 'dining', 1),
    ((24.2,-13.7), 'kitchen', 1),
]

doors_rot = [
    ((12.2,-9.6), 1.0, 'entrance'),
    ((16.56,-5.5), 1.0, 'entrance'),
    ((14.0,-8.51), 0.8, 'room'),
    ((14.82,-11.3), 0.9, 'room'),
    ((8.8,-9.6), 0.8, 'room'),
    ((8.8,-6.0), 0.8, 'room'),
    ((11.2,-10.4), 0.8, 'room'),
    ((9.5,-10.4), 0.7, 'room'),
    ((10.5,-8.2), 0.9, 'room'),
    ((8.8,-0.5), 0.8, 'room'),
    ((7.2,0.6), 0.7, 'room'),
    ((16.55,-13.9), 0.8, 'room'),
    ((17.95,-12.7), 0.8, 'room'),
    ((17.95,-9.3), 0.7, 'room'),
    ((20.0,-6.2), 0.8, 'room'),
    ((21.3,-6.2), 0.7, 'room'),
]

walls = [{'path':[R(p) for p in path], 'thickness':t} for path,t in walls_rot]
labels = [{'at':R(p), 'type':ty, **({'unit':u} if u is not None else {})} for p,ty,u in labels_rot]
doors = [{'at':R(p), 'width':w, 'kind':k} for p,w,k in doors_rot]
out = {'facade':FACADE, 'walls':walls, 'labels':labels, 'doors':doors}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ---- verify in rotated frame ----
outline_r = Polygon([rot(p) for p in data['outline']])
cores_r = [Polygon([rot(p) for p in c['polygon']]) for c in data['cores']]
core_union_r = unary_union(cores_r)
facade_band_r = outline_r.difference(outline_r.buffer(-FACADE))
walls_r = [LineString(path).buffer(max(t,0.002)/2, cap_style=2, join_style=2) for path,t in walls_rot]
wall_union_r = unary_union(walls_r)
space = outline_r.difference(facade_band_r).difference(wall_union_r).difference(core_union_r)
polys = list(space.geoms) if space.geom_type=='MultiPolygon' else [space]
print('num spaces:', len(polys))
unit_areas = {0:0.0, 1:0.0}
labelled_area = 0.0
for p,ty,u in labels_rot:
    pt = Point(p)
    found = [g for g in polys if g.contains(pt)]
    if not found:
        print('LABEL IN WALL/VOID:', ty, u, p); continue
    if len(found)>1: print('LABEL AMBIGUOUS:', ty, u, p)
    g = found[0]; a = g.area; labelled_area += a
    if u is not None: unit_areas[u]+=a
    print('%-10s unit=%s area=%6.2f' % (ty, u, a))
unlabelled = [g for g in polys if not any(Point(p).within(g) for p,_,_ in labels_rot)]
for g in unlabelled:
    print('unlabelled: %.3f bounds %s' % (g.area, tuple(round(v,2) for v in g.bounds)))
    if g.area > 0.05:
        print('   coords:', [tuple(round(v,3) for v in c) for c in g.exterior.coords])
print('unit net:', {k:round(v,2) for k,v in unit_areas.items()}, 'targets 95 / 110')
# door check: each door point on a wall centreline
for p,w,k in doors_rot:
    ok = any(abs(LineString(path).distance(Point(p)))<0.02 and t>0 for path,t in walls_rot)
    if not ok: print('DOOR NOT ON WALL:', p, k)
print('labelled+core+walls+facade / plate = %.3f' % ((labelled_area+core_union_r.area+wall_union_r.union(facade_band_r).area)/outline_r.area))

# ---- connectivity with doors cut ----
door_geoms = []
for p,w,k in doors_rot:
    pt = Point(p)
    best = None
    for path,t in walls_rot:
        if t<=0: continue
        ls = LineString(path)
        if ls.distance(pt) < 0.03:
            # find segment direction
            coords = list(ls.coords)
            for a,b in zip(coords[:-1],coords[1:]):
                seg = LineString([a,b])
                if seg.distance(pt) < 0.03:
                    d = ((b[0]-a[0]),(b[1]-a[1])); n = math.hypot(*d); d=(d[0]/n,d[1]/n)
                    ext = t/2+0.02
                    door_geoms.append(LineString([(p[0]-d[0]*ext,p[1]-d[1]*ext),(p[0]+d[0]*ext,p[1]+d[1]*ext)]).buffer(w/2, cap_style=2))
                    best = True
                    break
        if best: break
    if not best: print('DOOR WALL NOT FOUND:', p)
walls_cut = wall_union_r.difference(unary_union(door_geoms))
space2 = outline_r.difference(facade_band_r).difference(walls_cut).difference(core_union_r)
polys2 = list(space2.geoms) if space2.geom_type=='MultiPolygon' else [space2]
comp_of = {}
for p,ty,u in labels_rot:
    for i,g in enumerate(polys2):
        if g.contains(Point(p)): comp_of[(ty,u,p)] = i; break
u0 = set(v for (ty,u,p),v in comp_of.items() if u==0)
u1 = set(v for (ty,u,p),v in comp_of.items() if u==1)
pub = set(v for (ty,u,p),v in comp_of.items() if u is None)
print('unit0 components:', u0, ' unit1 components:', u1, ' public:', pub)
# entrance doors connect unit to public/stair?
for p,w,k in doors_rot:
    if k=='entrance':
        dg = [g for g in door_geoms if g.distance(Point(p))<0.01][0]
        print('entrance at', p, 'touches stair:', dg.intersects(cores_r[2]), 'touches hall comp:', any(dg.intersects(polys2[i]) for i in pub))
# stair door & lift door touch cores
for p in [(14.0,-8.51),(14.82,-11.3)]:
    dg = [g for g in door_geoms if g.distance(Point(p))<0.01][0]
    print('core door', p, 'touches core:', dg.intersects(core_union_r))
