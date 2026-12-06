import json, math
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
TH = math.radians(23.7)
C, S = math.cos(TH), math.sin(TH)
def fwd(p):
    x,y=p; return (x*C+y*S, -x*S+y*C)
def inv(p):
    t,s=p; return (t*C-s*S, t*S+s*C)

outline = Polygon(data['outline'])
cores=[]
for c in data['cores']:
    pg=c['polygon']
    if isinstance(pg,dict):
        p=Polygon(pg['exterior'], pg['holes'])
    else:
        p=Polygon(pg)
    cores.append(p)
coreU = unary_union(cores)
print('core areas:', [round(c.area,2) for c in cores], 'total', round(coreU.area,2))
fac=0.3
band = outline.difference(outline.buffer(-fac, join_style=2))
print('facade band area', round(band.area,2), 'perimeter', round(outline.length,2))
free = outline.buffer(-fac, join_style=2).difference(coreU)
print('free area (inside facade, minus cores):', round(free.area,2))
print('free geom type', free.geom_type, 'n parts', len(free.geoms) if free.geom_type=='MultiPolygon' else 1)
if free.geom_type=='MultiPolygon':
    for g in free.geoms:
        print('  part area', round(g.area,2), 'bounds', [round(v,2) for v in g.bounds])

# ASCII map in (t,s): t 16..33, s -10..42, step 0.5
# transform outline & cores to (t,s)
def tf_poly(p):
    ext=[fwd(q) for q in p.exterior.coords]
    holes=[[fwd(q) for q in h.coords] for h in p.interiors]
    return Polygon(ext,holes)
O=tf_poly(outline)
Cs=[tf_poly(c) for c in cores]
print('outline bounds ts', [round(v,2) for v in O.bounds])
rows=[]
s=42.0
while s>=-9.5:
    row=''
    t=16.0
    while t<=33.0:
        pt=Point(t,s)
        ch=' '
        if O.contains(pt):
            ch='.'
            if O.buffer(-fac,join_style=2).contains(pt): ch='-'
            for i,c in enumerate(Cs):
                if c.contains(pt): ch=str(i)
        row+=ch
        t+=0.5
    rows.append(f'{s:5.1f} '+row)
    s-=0.5
print('     '+''.join(str(int(16+i*0.5)%10) for i in range(35)))
print('\n'.join(rows))
