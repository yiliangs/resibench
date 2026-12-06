import math, json, itertools
from geo import *
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, linemerge

FAC = 0.30
P = dict(B2=21.9, U3N=3.6, S1E=16.5, N1E=16.3, L1E=32.94, U2NW=16.3, U2SW=16.5,
         NELOG_W=34.6, SELOG_W=33.7, SELOG_E=36.3, SELOG_N=-4.3, NLOG_S=7.8,
         SLOG_W=28.5, SLOG_N=-4.3)

def B(s0,t0,s1,t1): return box(s0,t0,s1,t1)
def clip(p): return p.intersection(RPLATE)

def spaces(P):
    b2,u3n,s1e,n1e,l1e=P['B2'],P['U3N'],P['S1E'],P['N1E'],P['L1E']
    u2nw,u2sw=P['U2NW'],P['U2SW']
    S=[]
    def add(i,p,u,t): S.append((i,p,u,t))
    # public landings
    add('land2', unary_union([B(13.754,-1.05,17.952,0.43), B(13.754,0.43,16.517,1.87), B(13.754,1.87,14.75,3.06)]), None,'corridor')
    add('land1', unary_union([B(27.911,-1.05,32.013,0.393), B(29.335,0.393,32.013,1.872), B(32.013,-1.05,l1e,4.405)]), None,'corridor')
    # unit 1
    add('u1_log', clip(B(7.85,-2.51,9.4,1.65)), 1,'balcony')
    add('u1_liv', clip(unary_union([B(9.4,-7.07,13.754,0.4), B(7.85,-7.07,9.4,-2.51)])), 1,'living')
    add('u1_kit', clip(B(13.754,-7.07,s1e,-1.05)), 1,'kitchen')
    add('u1_cor', unary_union([B(12.554,0.4,13.754,4.9), B(9.4,4.9,13.754,6.1)]), 1,'corridor')
    add('u1_sto', B(9.4,0.4,12.554,1.65), 1,'storeroom')
    add('u1_bath', B(9.4,1.65,11.4,4.9), 1,'bathroom')
    add('u1_wc', B(11.4,1.65,12.554,4.9), 1,'bathroom')
    add('u1_b1', clip(unary_union([B(7.85,6.1,10.6,10.86), B(7.85,1.65,9.4,6.1)])), 1,'bedroom')
    add('u1_b2', clip(B(10.6,6.1,13.754,9.77)), 1,'bedroom')
    add('u1_b3', clip(B(13.754,4.419,n1e,9.77)), 1,'bedroom')
    # unit 2
    add('u2_liv', clip(B(u2nw,4.419,b2,9.64)), 2,'living')
    add('u2_cor', unary_union([B(17.952,-1.05,b2,0.43), B(17.952,0.43,19.0,4.419), B(19.0,3.4,b2,4.419)]), 2,'corridor')
    add('u2_kit', B(19.0,1.9,b2,3.4), 2,'kitchen')
    add('u2_bath', B(19.0,0.43,b2,1.9), 2,'bathroom')
    add('u2_b1', clip(B(u2sw,-7.07,19.0,-1.05)), 2,'bedroom')
    add('u2_b2', clip(B(19.0,-7.07,b2,-1.05)), 2,'bedroom')
    # unit 3
    add('u3_liv', clip(B(24.5,-7.07,27.911,1.0)), 3,'living')
    add('u3_kit', B(24.5,1.0,27.911,u3n), 3,'kitchen')
    add('u3_cor', B(21.9,1.0,24.5,u3n), 3,'corridor')
    add('u3_b1', clip(B(b2,-7.07,24.5,-1.05)), 3,'bedroom')
    add('u3_bath', B(b2,-1.05,24.5,1.0), 3,'bathroom')
    # unit 0
    add('u0_liv', clip(unary_union([B(27.911,-7.07,32.013,-1.05), B(32.013,-7.07,38.017,-1.05), B(l1e,-1.05,38.017,0.393)]).difference(B(P['SELOG_W'],-5.71,P['SELOG_E'],P['SELOG_N'])).difference(B(P['SLOG_W'],-7.07,32.013,P['SLOG_N']))), 0,'living')
    add('u0_selog', clip(B(P['SELOG_W'],-5.71,P['SELOG_E'],P['SELOG_N'])), 0,'balcony')
    add('u0_slog', clip(B(P['SLOG_W'],-7.07,32.013,P['SLOG_N'])), 0,'balcony')
    add('u0_din', clip(B(l1e,0.393,38.017,3.0)), 0,'dining')
    add('u0_kit', clip(B(35.4,3.0,38.017,5.6)), 0,'kitchen')
    add('u0_b1', clip(unary_union([B(l1e,5.6,38.017,7.549), B(l1e,7.549,P['NELOG_W'],10.85)])), 0,'bedroom')
    add('u0_nelog', clip(B(P['NELOG_W'],7.549,37.944,10.849)), 0,'balcony')
    add('u0_b2', clip(B(28.5,5.6,32.013,9.76)), 0,'bedroom')
    add('u0_b3', clip(B(24.5,5.6,27.6,9.76)), 0,'bedroom')
    add('u0_bath', B(b2,u3n,24.5,6.6), 0,'bathroom')
    add('u0_wc', B(b2,6.6,24.5,P['NLOG_S']), 0,'bathroom')
    add('u0_nlog', clip(B(b2,P['NLOG_S'],24.5,9.66)), 0,'balcony')
    add('u0_cor', unary_union([B(24.5,u3n,28.5,5.6), B(28.5,4.405,32.013,5.6), B(27.6,5.6,28.5,9.76),
                               B(32.013,4.405,l1e,10.85), B(l1e,3.0,35.4,5.6)]), 0,'corridor')
    return S

OPEN = {frozenset(x) for x in [
 ('u1_liv','u1_kit'),
 ('u0_liv','u0_din'), ('u0_din','u0_cor'),
]}

def core_at(pt):
    return any(c.contains(Point(pt)) for c in RCORES)

def build_walls(S):
    meta={i:(u,t) for i,p,u,t in S}
    def classify(i,u,q):
        if not RPLATE.contains(Point(q)): return 'facade'
        if core_at(q): return 'core'
        for j,pj,uj,tj in S:
            if j!=i and pj.contains(Point(q)): return j
        return None
    def th_for(i,u,other):
        if other in ('facade',None): return None
        if other=='core': return 0.20
        uj,tj=meta[other]
        if frozenset((i,other)) in OPEN: return 0.0
        if u is None and uj is None: return 0.0
        if u is None or uj is None: return 0.20
        if u==uj: return 0.12
        return 0.20
    segs=[]
    for i,p,u,t in S:
        gs = p.geoms if p.geom_type=='MultiPolygon' else [p]
        for g in gs:
            for r in [g.exterior]+list(g.interiors):
                cs=list(r.coords)
                for a,b in zip(cs[:-1],cs[1:]):
                    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
                    if L<1e-6: continue
                    nx,ny=-dy/L,dx/L
                    n=max(2,int(math.ceil(L/0.08)))
                    runs=[]  # (th, start_frac, end_frac)
                    cur=None; start=0.0
                    for k in range(n):
                        f=(k+0.5)/n
                        mx,my=a[0]+dx*f, a[1]+dy*f
                        other=None
                        for sgn in (1,-1):
                            o=classify(i,u,(mx+sgn*nx*0.05, my+sgn*ny*0.05))
                            if o not in ('facade',None): other=o; break
                            other=o
                        th=th_for(i,u,other)
                        if th!=cur:
                            if cur is not None: runs.append((cur,start,f))
                            cur=th; start=f
                    if cur is not None: runs.append((cur,start,1.0))
                    for th,f0,f1 in runs:
                        if th is None: continue
                        pa=(a[0]+dx*f0,a[1]+dy*f0); pb=(a[0]+dx*f1,a[1]+dy*f1)
                        segs.append((pa,pb,th))
    segs+=[((16.517,1.8135),(17.952,1.8135),0.12), ((27.911,1.806),(29.335,1.806),0.14)]
    return segs

def merge_walls(walls):
    seen={}
    for a,b,th in walls:
        a=tuple(round(v,3) for v in a); b=tuple(round(v,3) for v in b)
        if a==b: continue
        key=(a,b) if a<=b else (b,a)
        seen[key]=max(seen.get(key,0),th)
    byth={}
    for (a,b),th in seen.items(): byth.setdefault(th,[]).append((a,b))
    out=[]
    for th,segs in byth.items():
        merged=linemerge(MultiLineString([list(s) for s in segs]))
        for g in (merged.geoms if hasattr(merged,'geoms') else [merged]):
            out.append((list(g.coords),th))
    return out

def to_orig(cs): return [[round(v,2) for v in irot(p)] for p in cs]

def make_doors(P):
    l1e=P['L1E']; b2=P['B2']; u3n=P['U3N']
    D=[
     ((13.754,0.8),1.0,'entrance'),   # u1
     ((17.952,-0.3),1.0,'entrance'),  # u2
     ((27.911,-0.3),1.0,'entrance'),  # u3
     ((l1e,-0.3),1.0,'entrance'),     # u0
     ((15.6,1.87),1.0,'room'),        # stair2
     ((16.517,1.1),0.9,'room'),       # elev2
     ((30.6,1.872),1.0,'room'),       # stair1
     ((29.335,1.1),0.9,'room'),       # elev1
     # u1
     ((13.1,0.4),0.8,'room'), ((9.4,-1.5),0.9,'room'), ((12.554,1.0),0.8,'room'),
     ((10.4,4.9),0.8,'room'), ((12.554,3.3),0.8,'room'), ((10.2,6.1),0.8,'room'),
     ((12.3,6.1),0.8,'room'), ((13.754,4.65),0.8,'room'),
     # u2
     ((18.4,4.419),0.8,'room'), ((19.0,2.6),0.8,'room'), ((19.0,1.2),0.8,'room'),
     ((17.7,-1.05),0.8,'room'), ((20.4,-1.05),0.8,'room'),
     # u3
     ((26.0,1.0),0.8,'room'), ((24.5,2.3),0.8,'room'), ((23.2,1.0),0.8,'room'), ((24.5,-4.0),0.8,'room'),
     # u0
     ((35.0,-4.3),0.9,'room'), ((34.0,5.6),0.8,'room'), ((35.4,4.3),0.8,'room'),
     ((30.0,5.6),0.8,'room'), ((27.6,7.0),0.8,'room'), ((24.5,4.6),0.8,'room'),
     ((23.2,6.6),0.8,'room'), ((24.5,8.2),0.9,'room'), ((P['NELOG_W'],8.5),0.9,'room'),
     ((P['SLOG_W'],-5.5),0.9,'room'),
    ]
    return [{"at":[round(v,2) for v in irot(p)],"width":w,"kind":k} for p,w,k in D]

def make_json(P):
    S=spaces(P)
    mw=merge_walls(build_walls(S))
    W=[{"path":to_orig(cs),"thickness":round(th,2)} for cs,th in mw]
    labels=[]
    for i,p,u,t in S:
        pp=p.intersection(RPLATE)
        for c in RCORES: pp=pp.difference(c)
        if pp.area<0.05: continue
        rp=pp.representative_point()
        d={"at":[round(v,2) for v in irot((rp.x,rp.y))],"type":t}
        if u is not None: d["unit"]=u
        labels.append(d)
    return {"facade":FAC,"walls":W,"labels":labels,"doors":make_doors(P)}, S

if __name__=="__main__":
    J,S=make_json(P)
    json.dump(J, open('/home/agent/work/layout.json','w'))
    print("walls",len(J['walls']),"labels",len(J['labels']),"doors",len(J['doors']))
