from check import *
import numpy as np

# ---- rule 17: edge alignment in ORIGINAL coords ----
main = None
oc = list(Polygon(DATA['outline']).exterior.coords)
from collections import defaultdict
gg = defaultdict(float); tot=0
for a,b in zip(oc[:-1],oc[1:]):
    L=math.dist(a,b); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    gg[round(ang,2)]+=L; tot+=L
# cluster within 5 deg
best=0; bestdir=None
for cand in np.arange(0,90,0.05):
    s=sum(v for k,v in gg.items() if min(abs(k-cand),90-abs(k-cand))<=5)
    if s>best: best=s; bestdir=cand
print('main dir mod90', round(bestdir,2), 'share', round(best/tot,3))

good=0; total=0
for rm in rooms:
    if rm['unit'] is None: continue
    p = to_orig(rm['poly'])
    cs=list(p.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        L=math.dist(a,b)
        if L<=0.5: continue
        total+=L
        ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
        d=min(abs(ang-bestdir),90-abs(ang-bestdir))
        d=min(d, abs(d-90))
        if d<=2: good+=L
print('rule17 aligned share', round(good/total,4), 'need 0.732')

# ---- rule 29 living pinch ----
for rm in rooms:
    if rm['type']!='living': continue
    p=rm['poly']
    er=p.buffer(-0.75, join_style=2)
    parts=[]
    def coll(g):
        if g.is_empty: return
        if isinstance(g,Polygon): parts.append(g)
        elif hasattr(g,'geoms'):
            for s in g.geoms: coll(s)
    coll(er)
    big=[]
    for q in parts:
        cov=q.buffer(0.75, join_style=1).intersection(p)
        if cov.area>=4: big.append(cov.area)
    print('living u',rm['unit'],'disc parts>=4m2:',len(big), [round(a,1) for a in big])

# ---- rule 22 daylight ----
for rm in rooms:
    if rm['type'] not in ('bedroom','living'): continue
    p=rm['poly']
    fac=p.boundary.intersection(BAND.buffer(0.02))
    pts=[]
    def cl(g):
        if g.is_empty: return
        if isinstance(g,(LineString,)): pts.append(g)
        elif hasattr(g,'geoms'):
            for s in g.geoms: cl(s)
    cl(fac)
    samples=[]
    for ls in pts:
        n=max(2,int(ls.length/0.25))
        for i in range(n+1):
            samples.append(ls.interpolate(i/n, normalized=True))
    minx,miny,maxx,maxy=p.bounds
    step=0.25
    ok=0; tt=0
    for x in np.arange(minx+step/2,maxx,step):
        for y in np.arange(miny+step/2,maxy,step):
            q=Point(x,y)
            if not p.contains(q): continue
            tt+=1
            for s in samples:
                if s.distance(q)<=6.0 and p.covers(LineString([(x,y),(s.x,s.y)])):
                    ok+=1; break
    print('rule22', rm['type'], rm['unit'], round(ok/tt,3))
