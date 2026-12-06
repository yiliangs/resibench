import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, transform
from geom import D, OUT, CORES
from frame import to_st, to_xy, u, v

FAC = 0.3
INNER = OUT.buffer(-FAC)

def clip_line_st(p0, p1, extend=0.0):
    """line in s,t coords -> xy path clipped to outline"""
    pts = p0 if isinstance(p0, list) else [p0, p1]
    ls = LineString([to_xy(p) for p in pts])
    inter = ls.intersection(OUT)
    if inter.is_empty: return None
    segs = []
    if inter.geom_type == 'LineString': segs = [inter]
    elif inter.geom_type == 'MultiLineString': segs = list(inter.geoms)
    out = []
    for g in segs:
        cs = list(g.coords)
        out.append([[round(c[0],2), round(c[1],2)] for c in cs])
    return out

class Layout:
    def __init__(self):
        self.walls = []   # (path_st, thickness)
        self.labels = []  # (s,t,type,unit)
        self.doors = []   # (s,t,width,kind)
    def wall(self, pts, th=0.12):
        self.walls.append((pts, th))
    def h(self, t, s0, s1, th=0.12):
        self.wall([(s0,t),(s1,t)], th)
    def v(self, s, t0, t1, th=0.12):
        self.wall([(s,t0),(s,t1)], th)
    def lab(self, s, t, ty, unit=None):
        self.labels.append((s,t,ty,unit))
    def door(self, s, t, w=0.9, kind='room'):
        self.doors.append((s,t,w,kind))
    def build(self):
        walls = []
        for pts, th in self.walls:
            if th == 0:
                segs = clip_line_st(pts, None)
                if segs:
                    for sg in segs: walls.append({'path': sg, 'thickness': 0})
                continue
            segs = clip_line_st(pts, None)
            if not segs: continue
            for sg in segs:
                walls.append({'path': sg, 'thickness': th})
        labels = []
        for s,t,ty,un in self.labels:
            x,y = to_xy((s,t))
            l = {'at':[round(x,2),round(y,2)], 'type':ty}
            if un is not None: l['unit']=un
            labels.append(l)
        doors = []
        for s,t,w,k in self.doors:
            x,y = to_xy((s,t))
            doors.append({'at':[round(x,2),round(y,2)],'width':w,'kind':k})
        return {'facade':FAC, 'walls':walls, 'labels':labels, 'doors':doors}

def regions(layout):
    wallgeoms=[LineString(w['path']).buffer(max(w['thickness'],0.001)/2, cap_style=2) for w in layout['walls']]
    solid = unary_union(wallgeoms+CORES)
    free = INNER.difference(solid)
    polys = list(free.geoms) if hasattr(free,'geoms') else [free]
    return polys, free

def report(layout, show_unused=True):
    polys, free = regions(layout)
    tot={}
    used=[]
    for l in layout['labels']:
        pt=Point(l['at'])
        hit=[p for p in polys if p.contains(pt)]
        if not hit:
            print(f"!! {l['type']} u={l.get('unit')} at {l['at']} -> NO REGION")
            continue
        p=hit[0]; used.append(p)
        un=l.get('unit')
        st = to_st(l['at'])
        print(f"{l['type']:10s} u={str(un):4s} area={p.area:7.2f}  st=({st[0]:6.2f},{st[1]:6.2f})")
        if un is not None and l['type']!='balcony': tot[un]=tot.get(un,0)+p.area
    print('unit totals:', {k:round(v,2) for k,v in sorted(tot.items())})
    print('targets   :', {p['unit_index']:p['net_area'] for p in D['programme']})
    print('delta     :', {k:round(tot.get(k,0)-p['net_area'],2) for k,p in enumerate(D['programme'])})
    if show_unused:
        unused = free.difference(unary_union(used)) if used else free
        gs = list(unused.geoms) if hasattr(unused,'geoms') else [unused]
        gs = [g for g in gs if g.area>0.02]
        gs.sort(key=lambda g:-g.area)
        print('unused pieces:', len(gs), 'total', round(unused.area,2))
        for g in gs[:25]:
            c=g.representative_point()
            st=to_st((c.x,c.y))
            print(f'   area={g.area:6.2f} st=({st[0]:6.2f},{st[1]:6.2f}) xy=({c.x:5.2f},{c.y:5.2f})')
    return tot
