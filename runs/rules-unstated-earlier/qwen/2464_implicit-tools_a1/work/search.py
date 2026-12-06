import design, itertools, json
from design import build, evaluate

base = dict(yb=-2.1, corrW=16.1, corrE=21.82, corrT=14.7, e0y=9.45, e1y=9.45,
         hb=10.2, lg0=10.8, a0=13.4, c0=4.7, d0=0.8, h2=14.3, b0=6.1, s0=4.3, w0=2.5,
         k0=16.5, hb1=10.2, h1e=27.5, k1=24.5, d1=27.5, ec=24.9, e0=5.2, e1=1.6,
         v0=6.5, m0=19.0, m1=0.6, w1=4.0)

def score(fac, overrides):
    design.FAC = fac
    p = dict(base); p.update(overrides)
    w,l,d = build(p)
    ua, fi, bl = evaluate(w,l,d, verbose=False)
    # room minima
    rooms = {}
    for f,lab in fi:
        if lab: rooms.setdefault(lab, []).append(f.area)
    bed0 = sorted(rooms.get(('bedroom',0),[]))
    bed1 = sorted(rooms.get(('bedroom',1),[]))
    liv0 = sum(rooms.get(('living',0),[0]))
    liv1 = sum(rooms.get(('living',1),[0]))
    n0 = ua.get(0,0); n1 = ua.get(1,0)
    pen = abs(n0-125)+abs(n1-125)
    if len(bed0)<4 or len(bed1)<4: pen+=100
    if bed0 and bed0[0]<9.0: pen+= (9.0-bed0[0])*5
    if bed1 and bed1[0]<9.0: pen+= (9.0-bed1[0])*5
    if liv1<15: pen+=(15-liv1)*2
    if liv0<18: pen+=(18-liv0)*2
    return pen, n0, n1, liv0, liv1, (bed0[0] if bed0 else 0), (bed1[0] if bed1 else 0)

best=[]
for fac in [0.4,0.45,0.5,0.55]:
    for yb in [-2.4,-2.2,-2.0,-1.8]:
        for lg0 in [9.8,10.4,11.0,11.6]:
            for d1 in [26.6,27.0,27.5]:
                ov=dict(yb=yb, lg0=lg0, a0=(lg0+16.1)/2+0.3, d1=d1, h1e=d1)
                s=score(fac, ov)
                best.append((s[0], fac, yb, lg0, d1, s[1:]))
best.sort(key=lambda r:r[0])
for b in best[:12]:
    print(round(b[0],2), 'fac',b[1],'yb',b[2],'lg0',b[3],'d1',b[4], '->', [round(x,2) for x in b[5]])
