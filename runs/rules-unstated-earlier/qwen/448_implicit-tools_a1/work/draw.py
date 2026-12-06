import math, json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, split
from shapely import affinity
from geom import OUT, CORES, DATA, rot
from raster import Canvas

ANG = 16.0  # design frame: original rotated by -ANG

def to_design(p): return rot(p, -ANG)
def to_orig(p): return rot(p, ANG)

UNIT_COLORS = [(255,220,180),(180,220,255),(200,255,200),(255,200,220),(230,200,255),(255,255,170)]
TYPE_MARK = {'living':(200,0,0),'kitchen':(0,150,0),'bedroom':(0,0,200),'bathroom':(0,150,150),
             'corridor':(120,120,120),'storeroom':(150,100,0),'dining':(200,0,200),'balcony':(0,200,0)}

def render_png(walls=None, labels=None, doors=None, fname='/home/agent/work/view.png', design=True, spaces=None):
    ang = -ANG if design else 0.0
    pts = [rot(p, ang) for p in OUT.exterior.coords]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    minx,maxx,miny,maxy = min(xs),max(xs),min(ys),max(ys)
    sc = 1300/max(maxx-minx, maxy-miny)
    W = int((maxx-minx)*sc)+40; H = int((maxy-miny)*sc)+40
    def T(p):
        q = rot(p, ang)
        return ((q[0]-minx)*sc+20, H-((q[1]-miny)*sc+20))
    cv = Canvas(W,H)
    cv.fill_geom(OUT, (240,240,240), T)
    if spaces:
        for sp, lab in spaces:
            col = UNIT_COLORS[lab['unit']%6] if lab and 'unit' in lab else ((210,210,210) if lab else (255,255,255))
            cv.fill_geom(sp, col, T)
    # grid every 1m in design frame
    if design:
        u0,u1 = math.floor(minx), math.ceil(maxx)
        v0,v1 = math.floor(miny), math.ceil(maxy)
        for u in range(u0,u1+1):
            a,b = to_orig((u,v0)), to_orig((u,v1))
            cv.line(T(a),T(b),(225,225,235) if u%5 else (190,190,210))
        for v in range(v0,v1+1):
            a,b = to_orig((u0,v)), to_orig((u1,v))
            cv.line(T(a),T(b),(225,225,235) if v%5 else (190,190,210))
    for c in CORES:
        cv.fill_geom(c, (130,130,130), T)
    if walls:
        for w in walls:
            ls = LineString(w['path'])
            if w['thickness'] > 0:
                cv.fill_geom(ls.buffer(w['thickness']/2, cap_style=2), (60,60,60), T)
            else:
                for a,b in zip(w['path'], w['path'][1:]):
                    cv.line(T(a),T(b),(255,0,0),1)
    if doors:
        for d in doors:
            x,y = T(d['at'])
            cv.disc(x,y,5,(0,180,0) if d['kind']=='entrance' else (0,220,220))
    if labels:
        for l in labels:
            x,y = T(l['at'])
            cv.disc(x,y,4,TYPE_MARK.get(l['type'],(0,0,0)))
    cv.save(fname)
    print('rendered', fname, W, H, 'design' if design else 'orig')

def wall_band(w):
    ls = LineString(w['path'])
    closed = w['path'][0] == w['path'][-1]
    if w['thickness'] == 0: return None
    return ls.buffer(w['thickness']/2, cap_style=2 if not closed else 1)

def compute_spaces(facade, walls, labels):
    interior = OUT.buffer(-facade, join_style=2)
    solids = [c for c in CORES]
    zero = []
    for w in walls:
        b = wall_band(w)
        if b is None: zero.append(LineString(w['path']))
        else: solids.append(b)
    rem = interior.difference(unary_union(solids))
    polys = list(rem.geoms) if rem.geom_type=='MultiPolygon' else [rem]
    out = []
    for p in polys:
        parts = [p]
        for z in zero:
            nxt = []
            for q in parts:
                if q.intersects(z):
                    r = split(q, z)
                    nxt.extend(list(r.geoms))
                else: nxt.append(q)
            parts = nxt
        out.extend(parts)
    res = []
    for p in out:
        if p.area < 0.05: continue
        labs = [l for l in labels if p.contains(Point(l['at']))]
        res.append((p, labs[0] if labs else None, len(labs)))
    return res

def check(facade, walls, labels, doors, verbose=True):
    spaces = compute_spaces(facade, walls, labels)
    totals = {}
    problems = []
    for p, lab, n in spaces:
        if n > 1: problems.append(f'multiple labels in one space at {lab}')
        if lab is None:
            problems.append(f'UNLABELED space area={p.area:.2f} centroid={p.centroid.coords[0]}')
            continue
        if 'unit' in lab:
            totals.setdefault(lab['unit'], []).append((lab['type'], round(p.area,2)))
        # core touch without wall
        for i,c in enumerate(CORES):
            shared = p.boundary.intersection(c.boundary)
            if shared.length > 0.1:
                problems.append(f"unit {lab.get('unit')} {lab['type']} touches core {i} without wall, len={shared.length:.2f}")
    if verbose:
        for u in sorted(totals):
            tgt = DATA['programme'][u]['net_area']
            s = sum(a for _,a in totals[u])
            print(f"unit {u}: net={s:.2f} target={tgt} diff={s-tgt:+.2f}  rooms={totals[u]}")
        pub = [round(p.area,2) for p,l,n in spaces if l and 'unit' not in l]
        print('public corridor areas:', pub)
        for pr in problems: print('PROBLEM:', pr)
    return spaces, totals, problems

def load_layout(fname='/home/agent/work/layout.json'):
    d = json.load(open(fname))
    return d['facade'], d['walls'], d['labels'], d['doors']

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        f,w,l,d = load_layout()
        spaces,_,_ = check(f,w,l,d)
        render_png(w,l,d,spaces=[(p,lab) for p,lab,n in spaces])
        render_png(w,l,d,fname='/home/agent/work/view_orig.png',design=False,spaces=[(p,lab) for p,lab,n in spaces])
    else:
        render_png()
        print('design-frame bounds:', unary_union([Point(to_design(p)) for p in OUT.exterior.coords]).bounds)
