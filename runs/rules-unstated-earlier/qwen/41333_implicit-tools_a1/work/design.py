import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import buffer as shbuffer

inp = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(inp['outline'])
print('plate area', outline.area)

theta = math.atan2(4.37, 10.6)
c, sn = math.cos(theta), math.sin(theta)
def to_xy(s, t):
    return (round(c*s - sn*t, 2), round(sn*s + c*t, 2))
def to_st(x, y):
    return (c*x + sn*y, -sn*x + c*y)

# check core alignment in rotated frame
for core in inp['cores']:
    poly = core['polygon']
    ext = poly['exterior'] if isinstance(poly, dict) else poly
    print(core['type'], [tuple(round(v,3) for v in to_st(x,y)) for x,y in ext])

FAC = 0.3
walls_st = [
    # core ring (stair outer s[9.29,13.105] t[2.72,6.55]; wall inner face 0.02 clear)
    ([(9.17,2.60),(13.225,2.60),(13.225,6.67),(9.17,6.67),(9.17,2.60)], 0.2),
    # unit1 | public corridor
    ([(13.225,7.6),(19.47,7.6)], 0.2),
    ([(13.225,6.67),(13.225,7.6)], 0.2),
    # unit0 | unit1 (above core)
    ([(9.17,6.67),(9.17,11.60)], 0.2),
    # unit0 internal
    ([(5.0,3.4),(9.17,3.4)], 0.12),
    ([(5.0,5.2),(8.17,5.2)], 0.12),
    ([(5.0,8.2),(8.17,8.2)], 0.12),
    ([(8.17,3.4),(8.17,11.60)], 0.12),
    ([(9.17,-1.8),(9.17,2.60)], 0.0),    # living | kitchen open
    ([(12.4,-1.8),(12.4,2.60)], 0.15),   # kitchen | public corridor (entrance u0)
    # unit1 internal
    ([(16.2,10.9),(19.47,10.9)], 0.12),  # bedroom | living
    ([(16.2,7.6),(16.2,10.9)], 0.12),    # bath | bedroom
    ([(14.4,7.6),(14.4,10.9)], 0.12),    # hall | bath
    ([(13.30,7.6),(13.30,10.9)], 0.0), # living strip | hall open
    ([(11.81,6.67),(11.81,11.55),(11.60,11.55)], 0.0), # kitchen | living strip open
    ([(13.30,10.9),(14.4,10.9)], 0.0),  # hall | living open
    ([(14.4,10.9),(16.2,10.9)], 0.12),   # bath | living
]
labels_st = [
    ((7.0,0.8),'living',0),
    ((10.4,0.6),'kitchen',0),
    ((6.5,4.3),'bathroom',0),
    ((8.7,7.5),'corridor',0),
    ((6.5,6.7),'bedroom',0),
    ((6.5,9.8),'bedroom',0),
    ((16.5,12.3),'living',1),
    ((10.5,9.0),'kitchen',1),
    ((13.8,9.0),'corridor',1),
    ((15.3,9.0),'bathroom',1),
    ((17.8,9.0),'bedroom',1),
    ((16.5,3.0),'corridor',None),
]
doors_st = [
    ((12.4,0.6),1.0,'entrance'),
    ((13.8,7.6),0.9,'entrance'),
    ((13.225,4.6),1.0,'room'),     # corridor -> staircase
    ((8.7,3.4),0.8,'room'),
    ((8.17,6.7),0.8,'room'),
    ((8.17,9.8),0.8,'room'),
    ((8.17,4.3),0.8,'room'),
    ((17.8,10.9),0.8,'room'),
    ((14.4,9.0),0.8,'room'),
]

walls = [{'path':[to_xy(*p) for p in path], 'thickness':th} for path,th in walls_st]
labels = [{'at':to_xy(*p), 'type':ty, **({'unit':u} if u is not None else {})} for p,ty,u in labels_st]
doors = [{'at':to_xy(*p), 'width':w, 'kind':k} for p,w,k in doors_st]
layout = {'facade':FAC, 'walls':walls, 'labels':labels, 'doors':doors}

# ---- verify with rounded coordinates ----
facade_inner = outline.buffer(-FAC, join_style=2)
wall_solids = []
for w in walls:
    if w['thickness'] > 0:
        wall_solids.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
core_solids = []
for core in inp['cores']:
    poly = core['polygon']
    ext = poly['exterior'] if isinstance(poly, dict) else poly
    core_solids.append(Polygon(ext))
blocked = unary_union(wall_solids + core_solids)
free = facade_inner.difference(blocked)
spaces = list(free.geoms) if isinstance(free, MultiPolygon) else [free]

# zero-thickness separators split spaces further
zero_lines = [LineString(w['path']) for w in walls if w['thickness']==0]
from shapely.ops import split, polygonize
def split_space(sp):
    pieces=[sp.boundary]
    def ext(ls):
        cs=list(ls.coords)
        if len(cs)<2: return None
        def push(a,b):
            dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
            return (b[0]+dx/L*0.002, b[1]+dy/L*0.002) if L>0 else b
        cs[0]=push(cs[1],cs[0]); cs[-1]=push(cs[-2],cs[-1])
        return LineString(cs)
    for zl in zero_lines:
        inter = zl.intersection(sp)
        if inter.is_empty: continue
        parts = list(inter.geoms) if inter.geom_type=='MultiLineString' else [inter]
        for p in parts:
            if p.geom_type=='LineString':
                e=ext(p)
                if e: pieces.append(e)
    return [p for p in polygonize(unary_union(pieces)) if p.area>1e-9]
all_spaces=[]
for sp in spaces:
    all_spaces.extend(split_space(sp))

net={0:0.0,1:0.0}
used=set()
for lab in labels:
    pt=Point(lab['at'])
    found=None
    for i,sp in enumerate(all_spaces):
        if sp.contains(pt) and (found is None or sp.area<all_spaces[found].area):
            found=i
    if found is None:
        print('LABEL NOT FOUND', lab); continue
    if found in used: print('DUPLICATE LABEL SPACE', lab)
    used.add(found)
    a=all_spaces[found].area
    print(f"{lab['type']:9s} u={lab.get('unit')} area={a:6.2f}")
    if lab.get('unit') is not None:
        net[lab['unit']]+=a
print('NET', {k:round(v,2) for k,v in net.items()}, 'targets', {p['unit_index']:p['net_area'] for p in inp['programme']})
lab_union=unary_union([all_spaces[i] for i in used])
unused_geom=facade_inner.difference(unary_union([lab_union, blocked]))
ug=list(unused_geom.geoms) if hasattr(unused_geom,'geoms') else [unused_geom]
print('unlabeled spaces >0.05:', [round(g.area,2) for g in ug if g.area>0.05])
print('total free', round(free.area,2))

# door checks: point on a wall centreline, and what each door connects
def space_name(pt):
    best=None
    for i,sp in enumerate(all_spaces):
        if sp.contains(pt) and (best is None or sp.area<all_spaces[best].area):
            best=i
    if best is None: return 'BLOCKED/OUTSIDE'
    for lab in labels:
        if lab['at']==list(all_spaces[best].representative_point().coords)[0]: pass
    for j,lab in enumerate(labels):
        p=Point(lab['at'])
        if all_spaces[best].contains(p):
            return f"{lab['type']}(u{lab.get('unit')})"
    return 'unlabeled'
for d in doors:
    pt=Point(d['at'])
    hit=None
    for w in walls:
        ls=LineString(w['path'])
        if ls.distance(pt) < 0.011 and w['thickness']>0:
            hit=w; break
    if hit is None:
        print('DOOR NOT ON WALL', d); continue
    ls=LineString(hit['path'])
    proj=ls.project(pt)
    a=ls.interpolate(max(0,proj-0.05)); b=ls.interpolate(min(ls.length,proj+0.05))
    dx,dy=b.x-a.x,b.y-a.y; L=math.hypot(dx,dy)
    nx,ny=-dy/L,dx/L
    off=hit['thickness']/2+0.08
    s1=space_name(Point(pt.x+nx*off,pt.y+ny*off)); s2=space_name(Point(pt.x-nx*off,pt.y-ny*off))
    print(f"door {d['kind']:8s} {d['at']} w={d['width']}: {s1} <-> {s2}")

json.dump(layout, open('/home/agent/work/layout.json','w'))
print('written')
