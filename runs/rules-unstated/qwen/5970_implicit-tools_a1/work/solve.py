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
    return unary_union([band(*r) for r in rects]).intersection(inner).difference(coreU).area
def gross(p):
    B1,B2,Ss,Sm,Sn=p
    return {0:terr((-2.42,7.37),(7.37,Ss,6,16.2)),
            1:terr((Ss,12.35,6,16.2),(12.35,B1)),
            4:terr((B1,27.06),(27.06,Sm,6,15.1)),
            3:terr((Sm,29.84,6,15.1),(29.84,B2)),
            5:terr((B2,46.76),(46.76,Sn,6,13.9)),
            2:terr((Sn,49.52,6,13.9),(49.52,59.34))}
target={0:110,1:100.3,4:94.3,3:94.3,5:106.3,2:116.4}
p=np.array([20.0,38.0,8.6,29.0,46.76])
# params index: 0=B1(u1/u4),1=B2(u3/u5),2=Ss(u0/u1),3=Sm(u4/u3),4=Sn(u5/u2)
# adjust param to fix left unit: Ss->u0, B1->u1, Sm->u4, B2->u3, Sn->u2
fix=[(2,0),(0,1),(3,4),(1,3),(4,2)]
for it in range(60):
    g=gross(p)
    for pi,ui in fix:
        err=target[ui]-g[ui]
        h=0.05; p2=p.copy(); p2[pi]+=h
        dg=(gross(p2)[ui]-g[ui])/h
        if abs(dg)>1e-6:
            step=err/dg
            step=max(-0.5,min(0.5,step))
            p[pi]+=step
        g=gross(p)
    p[4]=max(46.76,min(49.52,p[4]))
    p[2]=max(7.37,min(12.35,p[2])); p[3]=max(27.06,min(29.84,p[3]))
g=gross(p)
for k in [0,1,4,3,5,2]:
    print(f'u{k}: gross={g[k]:7.2f} net={ {0:100,1:87,2:107,3:81,4:81,5:93}[k]} diff={g[k]-{0:100,1:87,2:107,3:81,4:81,5:93}[k]:6.2f}')
print('params B1,B2,Ss,Sm,Sn =',[round(v,3) for v in p])
print('sum',round(sum(g.values()),2))
