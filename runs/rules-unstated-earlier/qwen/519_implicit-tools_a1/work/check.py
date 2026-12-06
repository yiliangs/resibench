import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import strtree

TH = math.radians(21.0); C, S = math.cos(TH), math.sin(TH)
def to_uv(p): return (p[0]*C+p[1]*S, -p[0]*S+p[1]*C)
def to_xy(p): return (round(p[0]*C-p[1]*S,2), round(p[0]*S+p[1]*C,2))

d = json.load(open('/home/agent/work/input.json'))
OUT = Polygon([to_uv(p) for p in d['outline']])
CORES = [Polygon([to_uv(p) for p in c['polygon']]) for c in d['cores']]

def build(layout):
    fac = layout['facade']
    band = OUT.difference(OUT.buffer(-fac))
    wallpolys = []
    for w in layout['walls']:
        pts = [to_uv(p) for p in w['path']]
        if w['thickness'] <= 0:
            continue
        ls = LineString(pts)
        wallpolys.append(ls.buffer(w['thickness']/2.0, cap_style=2, join_style=2))
    solids = unary_union([band]+wallpolys+CORES)
    free = OUT.difference(solids)
    faces = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
    return faces, solids

def report(layout, verbose=True):
    faces, solids = build(layout)
    # zero-thickness walls split faces logically; handle by cutting free with them
    zero = [LineString([to_uv(p) for p in w['path']]) for w in layout['walls'] if w['thickness']<=0]
    if zero:
        from shapely.ops import split, unary_union as uu
        # rebuild faces cutting by zero lines
        fac=layout['facade']; band=OUT.difference(OUT.buffer(-fac))
        wp=[LineString([to_uv(p) for p in w['path']]).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in layout['walls'] if w['thickness']>0]
        solids=unary_union([band]+wp+CORES)
        free=OUT.difference(solids)
        # cut free polygons by zero lines
        newfaces=[]
        for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]):
            pieces=[g]
            for zl in zero:
                nxt=[]
                for pc in pieces:
                    if pc.intersects(zl):
                        try:
                            r=split(pc,zl)
                            nxt.extend([x for x in r.geoms if x.area>0.05])
                        except Exception:
                            nxt.append(pc)
                    else: nxt.append(pc)
                pieces=nxt
            newfaces.extend(pieces)
        faces=newfaces
    labels=[]
    for lb in layout['labels']:
        p=Point(to_uv(lb['at']))
        hit=None
        for f in faces:
            if f.contains(p): hit=f; break
        labels.append((lb,hit))
    units={}
    pub=0.0; unused=0.0; bad=[]
    for lb,f in labels:
        if f is None: bad.append(('NO FACE',lb)); continue
        if lb['type']=='corridor' and 'unit' not in lb: pub+=f.area
        elif 'unit' in lb:
            if lb['type']!='balcony':
                units.setdefault(lb['unit'],[]).append((lb['type'],round(f.area,2)))
            else:
                units.setdefault(lb['unit'],[])
    labeled_area=sum(f.area for _,f in labels if f)
    total_free=sum(f.area for f in faces)
    if verbose:
        prog={p['unit_index']:p for p in d['programme']}
        for u in sorted(units):
            tot=sum(a for _,a in units[u])
            tgt=prog[u]['net_area']
            print(f"unit {u}: net {tot:.2f} target {tgt} diff {tot-tgt:+.2f}  rooms={units[u]}")
        print(f"public corridor {pub:.2f}  unused {total_free-labeled_area:.2f}  faces {len(faces)}")
        for b in bad: print("BAD",b)
    return units, pub, total_free-labeled_area, faces, bad

if __name__=='__main__':
    import sys
    layout=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout_uv.json'))
    report(layout)
