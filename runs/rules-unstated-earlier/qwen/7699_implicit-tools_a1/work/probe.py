import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
data = json.load(open('/home/agent/work/input.json'))
TH=math.radians(23.7); C,S=math.cos(TH),math.sin(TH)
def fwd(p): x,y=p; return (x*C+y*S,-x*S+y*C)
outline=Polygon(data['outline'])
cores=[]
for c in data['cores']:
    pg=c['polygon']
    cores.append(Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg))
def tf(p):
    return Polygon([fwd(q) for q in p.exterior.coords],[[fwd(q) for q in h.coords] for h in p.interiors])
O=tf(outline); Cs=[tf(c) for c in cores]
Ofill=Polygon(O.exterior.coords)
Cfill=unary_union([Polygon(c.exterior.coords) for c in Cs])
inner=Ofill.buffer(-0.3,join_style=2)
free=inner.difference(Cfill)

# For a horizontal scan line s=const, print free intervals in t
def scan_s(s):
    line=LineString([(15,s),(34,s)])
    inter=free.intersection(line)
    segs=[]
    if inter.geom_type=='LineString': segs=[inter]
    elif inter.geom_type=='MultiLineString': segs=list(inter.geoms)
    out=[]
    for g in segs:
        xs=[p[0] for p in g.coords]; out.append((round(min(xs),2),round(max(xs),2)))
    return out
def scan_t(t):
    line=LineString([(t,-10),(t,43)])
    inter=free.intersection(line)
    segs=[]
    if inter.geom_type=='LineString': segs=[inter]
    elif inter.geom_type=='MultiLineString': segs=list(inter.geoms)
    out=[]
    for g in segs:
        ys=[p[1] for p in g.coords]; out.append((round(min(ys),2),round(max(ys),2)))
    return out
print('LOWER BAR horizontal scans (s: t-intervals):')
for s in [-8.0,-7.5,-7.0,-6.5,-6.0,-5.0,-4.0,-3.0,-2.0,-1.0,0.0,0.5,1.0,2.0,2.5,3.0,4.0,5.0,6.0,7.0,7.3]:
    print(f'  s={s:5.1f}: {scan_s(s)}')
print('MIDDLE/UPPER horizontal scans:')
for s in [10.2,10.5,11.0,11.5,12.0,13.0,15.0,17.0,18.5,19.0,20.0,21.0,21.8,22.5,23.5,24.5,25.0,25.5,26.0,27.0,28.0,29.0,29.8,30.5,32.0,34.0,36.0,38.0,38.5,39.0,40.0,40.8]:
    print(f'  s={s:5.1f}: {scan_s(s)}')
print('vertical scans lower:')
for t in [18.0,19.0,20.0,21.0,22.0,23.0,24.0,25.0,25.5,26.0]:
    print(f'  t={t:5.1f}: {scan_t(t)}')
print('vertical scans mid/upper:')
for t in [17.5,18.0,19.0,19.5,20.0,21.0,22.0,23.0,24.0,25.0,25.5,26.0,26.5]:
    print(f'  t={t:5.1f}: {scan_t(t)}')
