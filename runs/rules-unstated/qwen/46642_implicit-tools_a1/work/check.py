import json, sys
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, split
from shapely import affinity
import math

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])
CORES = []
for c in DATA['cores']:
    p = c['polygon']
    CORES.append(Polygon(p['exterior'], p.get('holes', [])) if isinstance(p, dict) else Polygon(p))
CORE_U = unary_union(CORES)

def wall_geom(w, door_cut=False, doors=None):
    t = w['thickness']
    line = LineString(w['path'])
    half = max(t/2.0, 0.0005)
    g = line.buffer(half, cap_style=2, join_style=2)
    return g

def door_rect(d, walls):
    # find wall whose centreline passes near d
    at = Point(d['at'])
    best=None; bestd=1e9
    for w in walls:
        line=LineString(w['path'])
        dist=line.distance(at)
        if dist<bestd: bestd=dist; best=w
    w=best
    line=LineString(w['path'])
    # direction at nearest point
    proj=line.interpolate(line.project(at))
    eps=0.01
    p0=line.interpolate(max(0,line.project(at)-eps))
    p1=line.interpolate(min(line.length,line.project(at)+eps))
    dx,dy=p1.x-p0.x,p1.y-p0.y
    L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
    t=max(w['thickness'],0.02)
    hw=d['width']/2.0
    # rectangle along wall
    cx,cy=proj.x,proj.y
    nx,ny=-dy,dx
    pts=[(cx+dx*hw+nx*(t/2+0.02), cy+dy*hw+ny*(t/2+0.02)),
         (cx+dx*hw-nx*(t/2+0.02), cy+dy*hw-ny*(t/2+0.02)),
         (cx-dx*hw-nx*(t/2+0.02), cy-dy*hw-ny*(t/2+0.02)),
         (cx-dx*hw+nx*(t/2+0.02), cy-dy*hw+ny*(t/2+0.02))]
    return Polygon(pts)

def build(layout, cut_doors=False):
    facade=layout['facade']
    interior=OUTLINE.buffer(-facade, join_style=2)
    walls=layout['walls']
    wb=[wall_geom(w) for w in walls]
    if cut_doors:
        dr=[door_rect(d,walls) for d in layout['doors']]
        wb=[g.difference(unary_union(dr)) for g in wb]
    W=unary_union(wb)
    free=interior.difference(W).difference(CORE_U)
    comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>1e-6]
    return comps, W, interior

def report(layout, verbose=True):
    comps,W,interior=build(layout,False)
    labels=layout['labels']
    assigned={}
    unlabeled=[]
    for i,c in enumerate(comps):
        lab=None
        for L in labels:
            if c.contains(Point(L['at'])):
                lab=L; break
        if lab is None:
            unlabeled.append(c)
        else:
            assigned[i]=lab
    # area per unit
    from collections import defaultdict
    unit_area=defaultdict(float); unit_rooms=defaultdict(list)
    pub=0.0
    for i,lab in assigned.items():
        a=comps[i].area
        if 'unit' in lab and lab['unit'] is not None:
            if lab['type']!='balcony':
                unit_area[lab['unit']]+=a
            unit_rooms[lab['unit']].append((lab['type'],round(a,1)))
        else:
            pub+=a
    unused=sum(c.area for c in unlabeled)
    coverage=(OUTLINE.area-unused)/OUTLINE.area
    if verbose:
        print('coverage %.3f'%coverage, 'unused %.1f'%unused)
        print('public corridor %.1f'%pub)
        for u in sorted(unit_area):
            tgt=[p['net_area'] for p in DATA['programme'] if p['unit_index']==u][0]
            print('unit',u,'net %.1f'%unit_area[u],'target',tgt,'diff %+.1f'%(unit_area[u]-tgt))
            print('   ',unit_rooms[u])
        if unlabeled:
            print('UNUSED comps:',[(round(c.area,1), (round(c.representative_point().x,1),round(c.representative_point().y,1))) for c in unlabeled])
    # connectivity with doors
    comps_open,_,_=build(layout,True)
    def comp_of(pt):
        for i,c in enumerate(comps_open):
            if c.contains(Point(pt)): return i
        return None
    ok=True
    for u in sorted(unit_area):
        ids=set()
        for L in labels:
            if L.get('unit')==u:
                ids.add(comp_of(L['at']))
        if len(ids)!=1 or None in ids:
            ok=False; print('UNIT',u,'not internally connected', ids)
    # entrance: each unit component must touch corridor or stair via entrance door
    pub_ids=set()
    for L in labels:
        if L['type']=='corridor' and L.get('unit') is None:
            pub_ids.add(comp_of(L['at']))
    for u in sorted(unit_area):
        ids=set(comp_of(L['at']) for L in labels if L.get('unit')==u)
        # entrance doors for this unit: check door connects unit comp to pub comp
        found=False
        for d in layout['doors']:
            if d['kind']!='entrance': continue
            # door rect bridges two comps
            r=door_rect(d,layout['walls'])
            touched=set()
            for i,c in enumerate(comps_open):
                if c.intersects(r): touched.add(i)
            if (touched & ids) and (touched & pub_ids):
                found=True
        if not found:
            ok=False; print('UNIT',u,'no entrance to public corridor')
    print('circulation ok' if ok else 'CIRCULATION PROBLEM')
    return coverage, unit_area, unused

if __name__=='__main__':
    layout=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
    report(layout)
