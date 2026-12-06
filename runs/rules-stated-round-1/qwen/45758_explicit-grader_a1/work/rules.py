import math
from shapely.geometry import Polygon, Point, LineString, MultiPoint
from shapely.ops import unary_union
from shapely import get_parts
import check, finalize as F
from check import P, INNER, CORES_U, wall_poly

walls=F.walls; labels=F.labels; doors=F.doors
wu=unary_union([wall_poly(w) for w in walls if w['thickness']>0])
free=INNER.difference(CORES_U).difference(wu)
comps=[c for c in (get_parts(free) if free.geom_type=='MultiPolygon' else [free]) if c.area>1e-6]
rooms=[]
for c in comps:
    for l in labels:
        if c.contains(Point(l['at'])):
            rooms.append({'poly':c,'type':l['type'],'unit':l.get('unit'),'area':c.area}); break

def minrect(c):
    r=c.minimum_rotated_rectangle
    xs=list(r.exterior.coords)
    import math
    e=[math.dist(xs[i],xs[i+1]) for i in range(4)]
    return min(e),max(e)

facade_face=P.exterior.buffer(check.FAC+0.02)
print('=== ROOMS ===')
for r in rooms:
    c=r['poly']; s,l=minrect(c)
    fac=c.boundary.intersection(facade_face).length
    tag=f"u{r['unit']} {r['type']:9s} A={r['area']:6.2f} rect={s:.2f}x{l:.2f} ratio={s/l:.2f} facade={fac:.2f}"
    if r['type'] in ('bedroom','living'):
        glz = fac*1.4 >= r['area']/10
        day = c.intersection(facade_face.buffer(6.0)).area >= 0.5*r['area']
        tag+=f" min10={'OK' if r['area']>=10 else 'FAIL'} prop={'OK' if s/l>=0.37 else 'FAIL'} win={'OK' if fac>=1 else 'FAIL'} glz={'OK' if glz else 'FAIL'} day={'OK' if day else 'FAIL'}"
    if r['type']=='kitchen':
        tag+=f" min3.2={'OK' if r['area']>=3.2 else 'FAIL'} fill={r['area']/(s*l):.2f}"
    if r['type']=='bathroom':
        tag+=f" min1.2={'OK' if r['area']>=1.2 else 'FAIL'} width={'OK' if s>=1.26 else 'FAIL'}"
    print(tag)

# kitchen proportion rule 28 & 27
print('=== KITCHEN 27/28 ===')
for r in rooms:
    if r['type']!='kitchen': continue
    u=r['unit']; c=r['poly']; s,l=minrect(c)
    liv=[x for x in rooms if x['unit']==u and x['type']=='living']
    maxliv=max(x['area'] for x in liv)
    # open to living along long side?
    open_living=False
    for x in liv:
        shared=c.boundary.intersection(x['poly'].boundary).length
        if shared>=0.9*l: open_living=True
    if open_living:
        ok=s>=1.5
    else:
        ok=l<=2*s
    print(f"u{u} kitchen A={r['area']:.2f} maxliv={maxliv:.2f} 27={'OK' if r['area']<=maxliv else 'FAIL'} 28={'OK' if ok else 'FAIL'} (open={open_living}, s={s:.2f} l={l:.2f})")

# demising: different units touching without wall
print('=== DEMISING touch ===')
for i in range(len(rooms)):
    for j in range(i+1,len(rooms)):
        a,b=rooms[i],rooms[j]
        if a['unit']==b['unit']: continue
        if a['unit'] is None or b['unit'] is None: continue
        inter=a['poly'].boundary.intersection(b['poly'].boundary)
        if inter.length>0.05:
            print('  TOUCH units',a['unit'],b['unit'],a['type'],b['type'],'len',round(inter.length,2))
print('=== corridor share ===')
cor=sum(r['area'] for r in rooms if r['type']=='corridor' and r['unit'] is None)
print('corridor',round(cor,2),'share%',round(100*cor/P.area,2))
