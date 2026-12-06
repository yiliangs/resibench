import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]
O=(0.0,2.14); ev=(2.55,14.68); L=math.hypot(*ev); ev=(ev[0]/L,ev[1]/L); eu=(ev[1],-ev[0])
def xy(u,v): return (O[0]+u*eu[0]+v*ev[0], O[1]+u*eu[1]+v*ev[1])

FAC=0.3
# params
VS=5.5      # W1
VN=9.80     # W2
UC=9.2      # corridor east / kitchen0 west
HALL1_V=11.0
LOG_U=9.2; LOG_V=12.8
walls=[]
def W(pts,t): walls.append((pts,t))
# demising
W([(0.1,VS),(UC,VS)],0.2)
W([(0.1,VN),(12.75,VN)],0.2)
# stair enclosure
W([(4.576,VS),(4.576,VN)],0.16)            # west
W([(4.576,6.135),(6.29,6.135)],0.16)       # south
W([(6.25,6.135),(6.25,7.18)],0.16)         # lower east
W([(5.867,7.18),(5.867,8.69)],0.16)        # flight east
W([(6.28,8.69),(6.28,VN)],0.16)            # upper east
W([(5.867,7.18),(6.25,7.18)],0.16)
W([(5.867,8.69),(6.28,8.69)],0.16)
# corridor east / kitchen0 west
W([(UC,VS),(UC,VN)],0.15)
# kitchen0 / living0 open separator
W([(UC,VS),(12.45,VS)],0.0)
# unit0 south bar
W([(3.3,0.1),(3.3,4.1)],0.12)
W([(0.1,4.1),(8.3,4.1)],0.12)
W([(8.3,0.1),(8.3,VS)],0.12)
W([(3.5,4.1),(3.5,VS)],0.12)
# shaft enclosure
W([(6.288,0.1),(6.288,4.1)],0.1)
W([(6.568,0.1),(6.568,4.1)],0.1)
W([(6.288,2.614),(6.568,2.614)],0.1)
W([(6.288,0.34),(6.568,0.34)],0.1)
W([(6.428,2.664),(6.428,4.1)],0.18)
# unit1 west block
W([(0.1,7.0),(4.576,7.0)],0.12)
# unit1 north bar
W([(1.5,VN),(1.5,HALL1_V)],0.12)
W([(0.1,HALL1_V),(8.6,HALL1_V)],0.12)
W([(3.6,HALL1_V),(3.6,14.7)],0.12)
W([(6.2,HALL1_V),(6.2,14.7)],0.12)
W([(8.6,VN),(8.6,HALL1_V)],0.12)
# loggia
W([(LOG_U,LOG_V),(12.75,LOG_V)],0.15)
W([(LOG_U,LOG_V),(LOG_U,14.7)],0.15)

labels=[
 (1.8,2.0,'bedroom',0),(4.8,2.0,'bedroom',0),(7.4,2.0,'bathroom',0),
 (1.8,4.75,'storeroom',0),(6.0,4.75,'corridor',0),(10.3,2.5,'living',0),(10.8,9.0,'kitchen',0),
 (2.0,6.3,'bathroom',1),(2.0,8.3,'bedroom',1),(0.9,10.4,'storeroom',1),(5.0,10.4,'corridor',1),
 (2.0,12.8,'bedroom',1),(4.9,12.8,'kitchen',1),(7.3,13.3,'living',1),(11.0,13.5,'balcony',1),
 (8.0,7.6,'corridor',None),
]
doors=[
 (7.5,VS,0.95,'entrance'),(7.5,VN,0.95,'entrance'),(6.28,9.2,1.0,'room'),
 (2.0,4.1,0.8,'room'),(4.8,4.1,0.8,'room'),(7.4,4.1,0.8,'room'),(3.5,4.75,0.8,'room'),(8.3,4.75,0.8,'room'),
 (2.5,7.0,0.8,'room'),(2.5,VN,0.8,'room'),(1.5,10.4,0.8,'room'),(2.5,HALL1_V,0.8,'room'),
 (5.0,HALL1_V,0.8,'room'),(8.6,10.4,0.8,'room'),(10.5,LOG_V,0.8,'room'),
]

# build geometry in xy
interior = outline.buffer(-FAC)
wall_polys=[]; zero_lines=[]
for pts,t in walls:
    line=LineString([xy(u,v) for u,v in pts])
    if t<=0: zero_lines.append(line); continue
    wall_polys.append(line.buffer(t/2, cap_style=2, join_style=2))
walls_union=unary_union(wall_polys)
free = interior.difference(unary_union(cores)).difference(walls_union)
for zl in zero_lines:
    free = free.difference(zl.buffer(1e-4, cap_style=2))
regions = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
print('num regions', len(regions))
unit_area={0:0.0,1:0.0}; pub=0.0; balc=0.0
used=[]
for (u,v,typ,un) in labels:
    p=Point(xy(u,v))
    hit=[r for r in regions if r.contains(p)]
    if not hit:
        print('LABEL MISS', typ, un, (u,v)); continue
    r=max(hit,key=lambda r:r.area)
    used.append(r)
    a=r.area
    print(f'{typ:9} unit={un} area={a:6.2f}')
    if typ=='balcony': balc+=a
    elif un is None: pub+=a
    else: unit_area[un]+=a
unused = free.difference(unary_union(used))
ua = unused.area
print('unit0 net', round(unit_area[0],2), 'target 66')
print('unit1 net', round(unit_area[1],2), 'target 65')
print('public corridor', round(pub,2), 'balcony', round(balc,2))
print('unused floor', round(ua,3), 'coverage', round(1-ua/outline.area,4))
if ua>0.05:
    for g in (unused.geoms if unused.geom_type=='MultiPolygon' else [unused]):
        if g.area>0.02:
            c=g.centroid; print('  unused patch area',round(g.area,3),'at xy',round(c.x,2),round(c.y,2))

def r2(p): return [round(p[0],2),round(p[1],2)]
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for pts,t in walls:
    out['walls'].append({'path':[r2(xy(u,v)) for u,v in pts],'thickness':t})
for (u,v,typ,un) in labels:
    d={'at':r2(xy(u,v)),'type':typ}
    if un is not None: d['unit']=un
    out['labels'].append(d)
for (u,v,w,k) in doors:
    out['doors'].append({'at':r2(xy(u,v)),'width':w,'kind':k})
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json')
