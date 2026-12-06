import json, math
from shapely.geometry import Polygon, LineString
inp=json.load(open('/home/agent/work/input.json'))
d=(0.6040096014370102,-0.7969770394257942)
n=(0.7969770394257942,0.6040096014370102)
def to_st(p): return (p[0]*d[0]+p[1]*d[1], p[0]*n[0]+p[1]*n[1])
def to_xy(s,t): return (s*d[0]+t*n[0], s*d[1]+t*n[1])
coords=inp['outline']
st=[to_st(p) for p in coords]
s0=min(p[0] for p in st); t0=min(p[1] for p in st)
st=[(p[0]-s0,p[1]-t0) for p in st]
print('s range 0..%.3f  t range 0..%.3f'%(max(p[0] for p in st),max(p[1] for p in st)))
# long edges (parallel to s) with length>2: report t
for i in range(len(st)):
    a=st[i]; b=st[(i+1)%len(st)]
    L=math.hypot(b[0]-a[0],b[1]-a[1])
    if L>2.0 and abs(b[1]-a[1])<0.05:
        print('H edge L=%.2f s[%.2f,%.2f] t=%.3f'%(L,min(a[0],b[0]),max(a[0],b[0]),a[1]))
for i in range(len(st)):
    a=st[i]; b=st[(i+1)%len(st)]
    L=math.hypot(b[0]-a[0],b[1]-a[1])
    if L>2.0 and abs(b[0]-a[0])<0.05:
        print('V edge L=%.2f t[%.2f,%.2f] s=%.3f'%(L,min(a[1],b[1]),max(a[1],b[1]),a[0]))
poly=Polygon(st)
print('area',poly.area)
for c in inp['cores']:
    pts=[(to_st(p)[0]-s0,to_st(p)[1]-t0) for p in c['polygon']]
    sx=[p[0] for p in pts]; sy=[p[1] for p in pts]
    print(c['type'],'s[%.3f,%.3f] t[%.3f,%.3f]'%(min(sx),max(sx),min(sy),max(sy)))
