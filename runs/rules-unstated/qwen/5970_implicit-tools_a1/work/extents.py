import json, numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
INP=json.load(open('/home/agent/work/input.json')); outline=Polygon(INP['outline'])
d=np.array([-0.1403,1.0]); d/=np.linalg.norm(d); u=np.array([d[1],-d[0]])
def st(p): p=np.array(p); return (float(p@d),float(p@u))
def xy(s,t): p=s*d+t*u; return (float(p[0]),float(p[1]))
inner=outline.buffer(-0.30,join_style=2)
# sample west/east facade t at given s by intersecting inner with a long t-line
def fac(s):
    ln=LineString([xy(s,5),xy(s,28)])
    inter=inner.intersection(ln)
    ts=[]
    for g in (inter.geoms if hasattr(inter,'geoms') else [inter]):
        for c in g.coords: ts.append(st(c)[1])
    return (min(ts),max(ts)) if ts else None
for s in [-2.0,0,2,4,6,7.37,8.82,10,12.35,14,16,18,19.52,21,23,25,27.06,28.45,29.84,31,33,35,37.47,39,41,43,45,46.76,48,49.52,51,53,55,57,59]:
    f=fac(s)
    print(f's={s:6.2f}  west={f[0]:6.2f} east={f[1]:6.2f} width={f[1]-f[0]:5.2f}')
