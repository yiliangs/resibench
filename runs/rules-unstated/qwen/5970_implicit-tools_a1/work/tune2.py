import json, numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
INP=json.load(open('/home/agent/work/input.json')); outline=Polygon(INP['outline'])
d=np.array([-0.1403,1.0]); d/=np.linalg.norm(d); u=np.array([d[1],-d[0]])
def xy(s,t): p=s*d+t*u; return (float(p[0]),float(p[1]))
def P(pts): return Polygon([xy(s,t) for s,t in pts])
inner=outline.buffer(-0.30,join_style=2); coreU=unary_union([Polygon(c['polygon']) for c in INP['cores']])
def band(s0,s1,t0=6.,t1=27.): return P([(s0,t0),(s1,t0),(s1,t1),(s0,t1)])
def terr(*rects):
    g=unary_union([band(*r) for r in rects])
    return g.intersection(inner).difference(coreU).area
nets={0:100,1:87,2:107,3:81,4:81,5:93}
def gross(B1,B2,Ss,Sm,Sn):
    g={}
    g[0]=terr((-2.42,7.37),(7.37,Ss,6,16.2))
    g[1]=terr((Ss,12.35,6,16.2),(12.35,B1))
    g[4]=terr((B1,27.06),(27.06,Sm,6,15.1))
    g[3]=terr((Sm,29.84,6,15.1),(29.84,B2))
    g[5]=terr((B2,46.76),(46.76,Sn,6,13.9))
    g[2]=terr((Sn,49.52,6,13.9),(49.52,59.34))
    return g
def show(B1,B2,Ss,Sm,Sn):
    g=gross(B1,B2,Ss,Sm,Sn)
    for k in [0,1,4,3,5,2]:
        print(f'u{k}: gross={g[k]:7.2f} net={nets[k]} diff={g[k]-nets[k]:6.2f}')
    print('sum',round(sum(g.values()),2),'params',B1,B2,Ss,Sm,Sn)
show(20.0,38.0,8.6,29.0,46.76)
