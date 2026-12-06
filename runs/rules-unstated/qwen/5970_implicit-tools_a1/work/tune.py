import json, numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
INP=json.load(open('/home/agent/work/input.json')); outline=Polygon(INP['outline'])
d=np.array([-0.1403,1.0]); d/=np.linalg.norm(d); u=np.array([d[1],-d[0]])
def xy(s,t): p=s*d+t*u; return (float(p[0]),float(p[1]))
def P(pts): return Polygon([xy(s,t) for s,t in pts])
inner=outline.buffer(-0.30,join_style=2); coreU=unary_union([Polygon(c['polygon']) for c in INP['cores']])
def band(s0,s1,t0=6.,t1=27.): return P([(s0,t0),(s1,t0),(s1,t1),(s0,t1)])
def terr(s0,s1,wrap=None):
    g=band(s0,s1)
    if wrap: g=unary_union([g,band(*wrap)])
    return g.intersection(inner).difference(coreU)
wrap_s=(7.37,12.35,6.,16.2); wrap_m=(27.06,29.84,6.,15.1); wrap_n=(46.76,49.52,6.,13.9)
nets={0:100,1:87,2:107,3:81,4:81,5:93}
def report(B1,B2,ws='u0',wm='u4',wn='u2'):
    W={'u0':wrap_s,'u1':wrap_s,'u4':wrap_m,'u3':wrap_m,'u5':wrap_n,'u2':wrap_n}
    units={0:terr(-2.42,7.37, W.get(ws) if ws=='u0' else None),
           1:terr(12.35,B1, wrap_s if ws=='u1' else None),
           4:terr(B1,27.06, wrap_m if wm=='u4' else None),
           3:terr(29.84,B2, wrap_m if wm=='u3' else None),
           5:terr(B2,46.76, wrap_n if wn=='u5' else None),
           2:terr(49.52,59.34, wrap_n if wn=='u2' else None)}
    tot=0
    for k in [0,1,4,3,5,2]:
        a=units[k].area; tot+=a
        print(f'u{k}: gross={a:7.2f} net={nets[k]} diff={a-nets[k]:6.2f}')
    print('sum',round(tot,2))
print('=== wraps to south units (u0,u4,u5) B1=18.6 B2=38.6 ===')
report(18.6,38.6,'u0','u4','u5')
print('=== wraps u0,u4,u2 ===')
report(18.6,38.6,'u0','u4','u2')
