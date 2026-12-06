import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
OUT = Polygon(data['outline'])
lay = json.load(open('layout.json'))
FAC = lay['facade']

cores=[]
for core in data['cores']:
    p=core['polygon']
    poly = Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append(poly)
CORE=unary_union(cores)

facade = OUT.difference(OUT.buffer(-FAC))
bands=[]
zero=[]
for w in lay['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0:
        bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    else:
        zero.append(ls)
WALL=unary_union(bands)

free = OUT.difference(facade).difference(WALL).difference(CORE)
def polys(g):
    if g.geom_type=='Polygon': return [g]
    if hasattr(g,'geoms'):
        out=[]
        for x in g.geoms: out+=polys(x)
        return out
    return []
parts = polys(free)
# split by zero-thickness lines
for zl in zero:
    new=[]
    for p in parts:
        try:
            r=split(p, zl)
            new+=polys(r)
        except Exception:
            new.append(p)
    parts=new
parts=[g for g in parts if g.area>0.05]

# assign labels
def label_at(pt):
    for l in lay['labels']:
        if Point(l['at']).distance(pt)<1e-6:
            return l
    return None

print('num free components:', len(parts))
rooms=[]
for g in parts:
    labs=[l for l in lay['labels'] if g.contains(Point(l['at']))]
    rooms.append((g,labs))

# report
unit_area={}
for g,labs in rooms:
    if len(labs)==1:
        l=labs[0]; un=l.get('unit'); t=l['type']
        if un is not None and t!='balcony':
            unit_area[un]=unit_area.get(un,0)+g.area
        print(f"{t:10s} u{str(un):4s} area={g.area:6.2f}  at {l['at']}")
    else:
        print(f"!! component area={g.area:6.2f} labels={len(labs)} -> {[ (l['type'],l.get('unit')) for l in labs]}")
print('UNIT NET AREAS:', {k:round(v,2) for k,v in sorted(unit_area.items())})
print('targets: 0=127(114.3-139.7) 1=104(93.6-114.4) 2=87(78.3-95.7)')

# coverage
covered = unary_union([facade,WALL,CORE]+[g for g,_ in rooms])
print('coverage frac (no doors):', covered.area/OUT.area)
unused = OUT.difference(covered)
up=polys(unused)
ua = sum(g.area for g in up)
print('unused area:', round(ua,2), 'frac', round(ua/OUT.area,4))
ug=[g for g in up if g.area>0.3]
for g in sorted(ug,key=lambda x:-x.area)[:8]:
    print('  unused piece', round(g.area,2), 'centroid', [round(c,2) for c in g.centroid.coords[0]])
