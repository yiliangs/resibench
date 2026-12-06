import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from geom import DATA, OUT, to_uv, to_xy

F = float(sys.argv[1]) if len(sys.argv)>1 else 0.30
CN = 5.5          # corridor north edge (west of core)
CW = 14.4         # corridor west edge
B1E = 13.3        # unit1 bedroom1 east / hall west
HDE = 15.6        # hall east / dining west
DBE = 18.2        # dining east / bedroom2 west
B2W = 13.6        # bath2 west / st2 east

walls_uv = []
def W(path, t): walls_uv.append((path, t))

# demising / corridor / core
W([(9.58,4.5),(CW,4.5),(CW,CN),(19.31,CN),(19.31,4.5),(22.34,4.5)], 0.2)
W([(CW,1.92),(22.34,1.92)], 0.2)        # corridor south + core bottom
W([(CW,1.92),(CW,CN)], 0.2)             # corridor west

# ---- unit1 ----
W([(9.35,1.92),(CW,1.92)], 0.12)        # bedroom3 | bedroom1/hall (door 13.5)
W([(B1E,-2.92),(B1E,1.92)], 0.12)       # bedroom1 | hall (door -1.2)
W([(9.35,0.72),(B1E,0.72)], 0.12)       # bedroom1 | bath1/st1 (door 10.5)
W([(11.6,0.72),(11.6,1.92)], 0.12)      # bath1 | st1
W([(HDE,-2.92),(HDE,1.92)], 0.0)        # hall | dining open
W([(DBE,-2.92),(DBE,1.92)], 0.12)       # dining | bedroom2 (door 0.5)
W([(11.02,-2.92),(16.0,-2.92)], 0.12)   # leg zone | R1 (bath2 door 14.5)
W([(16.0,-2.92),(DBE,-2.92)], 0.0)      # living | dining open
W([(DBE,-2.92),(21.67,-2.92)], 0.12)    # living | bedroom2
W([(11.02,-5.6),(16.0,-5.6)], 0.12)     # kitchen | st2/bath2 (st2 door 12.0)
W([(16.0,-8.47),(16.0,-5.6)], 0.0)      # kitchen | living open
W([(16.0,-5.6),(16.0,-2.92)], 0.12)     # bath2 | living

# ---- unit0 ----
W([(12.0,5.5),(12.0,6.7)], 0.12)        # bedroomB | hall (door 6.1)
W([(12.0,6.7),(13.2,6.7)], 0.12)        # bedroomB | hall
W([(12.0,5.5),(14.4,5.5)], 0.12)        # bedroomB wing | hall
W([(13.2,6.7),(15.0,6.7)], 0.12)        # storage | hall
W([(15.0,6.7),(17.0,6.7),(17.0,5.5)], 0.0)  # living | hall open
W([(13.2,6.7),(13.2,9.35)], 0.12)       # bedroomB | storage/bath
W([(13.2,7.9),(15.0,7.9)], 0.12)        # storage | bath
W([(15.0,6.7),(15.0,10.5)], 0.12)       # storage/bath | living (doors 7.3,8.6)
W([(10.49,9.35),(15.0,9.35)], 0.12)     # bedroomA | bedroomB/bath
W([(14.5,9.35),(14.5,13.39)], 0.12)     # bedroomA | dining/living (door 10.0)
W([(17.0,10.5),(17.0,13.39)], 0.12)     # dining | kitchen
W([(14.5,10.5),(21.67,10.5)], 0.0)      # living | dining/kitchen open

labels_uv = [
    ((19.0,7.5),'living',0),
    ((19.5,12.0),'kitchen',0),
    ((15.8,12.0),'dining',0),
    ((12.3,11.5),'bedroom',0),
    ((11.0,7.8),'bedroom',0),
    ((14.1,8.6),'bathroom',0),
    ((14.1,7.3),'storeroom',0),
    ((14.5,6.1),'corridor',0),
    ((18.8,-6.0),'living',1),
    ((13.5,-7.0),'kitchen',1),
    ((17.0,-0.5),'dining',1),
    ((11.0,-1.2),'bedroom',1),
    ((20.0,-0.5),'bedroom',1),
    ((11.5,3.2),'bedroom',1),
    ((10.4,1.2),'bathroom',1),
    ((13.0,-4.2),'bathroom',1),
    ((12.3,1.2),'storeroom',1),
    ((14.5,-0.5),'corridor',1),
    ((16.9,3.2),'corridor',None),
]

doors_uv = [
    ((16.0,CN),0.95,'entrance'),
    ((12.0,6.1),0.8,'room'),
    ((14.5,10.0),0.8,'room'),
    ((15.0,8.6),0.8,'room'),
    ((15.0,7.3),0.7,'room'),
    ((17.0,1.92),0.95,'entrance'),
    ((B1E,-1.2),0.8,'room'),
    ((13.9,1.92),0.8,'room'),
    ((DBE,0.5),0.8,'room'),
    ((10.5,0.72),0.8,'room'),
    ((14.5,-2.92),0.8,'room'),
    ((12.4,0.72),0.7,'room'),
]

def r2(p): return [round(p[0],2), round(p[1],2)]
layout = {
    'facade': F,
    'walls': [{'path':[r2(to_xy(p)) for p in path], 'thickness':t} for path,t in walls_uv],
    'labels': [{'at':r2(to_xy(p)), 'type':ty, **({'unit':u} if u is not None else {})} for p,ty,u in labels_uv],
    'doors': [{'at':r2(to_xy(p)), 'width':w, 'kind':k} for p,w,k in doors_uv],
}
json.dump(layout, open('layout.json','w'), indent=1)

# ---- local converter ----
facade_band = OUT.difference(OUT.buffer(-F))
cores = [Polygon(c['polygon']) for c in DATA['cores']]
bands = [facade_band] + [LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
                         for w in layout['walls'] if w['thickness']>0] + cores
solid = unary_union(bands)
free = OUT.difference(solid)
zero_lines = []
for path,t in walls_uv:
    if t==0:
        pts=[to_xy(p) for p in path]
        # extend first and last segment ends
        a,b=pts[0],pts[1]; du,dv=b[0]-a[0],b[1]-a[1]; ln=math.hypot(du,dv)
        pts[0]=(a[0]-du/ln*1.0,a[1]-dv/ln*1.0)
        a,b=pts[-2],pts[-1]; du,dv=b[0]-a[0],b[1]-a[1]; ln=math.hypot(du,dv)
        pts[-1]=(b[0]+du/ln*1.0,b[1]+dv/ln*1.0)
        zero_lines.append(LineString(pts))
polys = [free] if free.geom_type=='Polygon' else list(free.geoms)
for zl in zero_lines:
    nxt=[]
    for poly in polys:
        if zl.intersects(poly):
            try: nxt.extend(list(split(poly,zl).geoms))
            except Exception: nxt.append(poly)
        else: nxt.append(poly)
    polys=nxt

unit_areas={0:0.0,1:0.0}; pub=0.0; used=0.0
for poly in polys:
    lab=None
    for l in layout['labels']:
        if poly.contains(Point(l['at'])): lab=l; break
    if lab is None:
        if poly.area>0.05: print(f'  UNUSED area={poly.area:.2f} uv={to_uv((poly.centroid.x,poly.centroid.y))}')
        continue
    used+=poly.area; u=lab.get('unit')
    cu=to_uv((poly.centroid.x,poly.centroid.y))
    print(f"  {lab['type']:10s} u={u} area={poly.area:.2f} uv=({cu[0]:.1f},{cu[1]:.1f})")
    if u is None: pub+=poly.area
    else: unit_areas[u]+=poly.area
print('unit nets', {k:round(v,2) for k,v in unit_areas.items()})
print('public corridor', round(pub,2), 'share', round(pub/DATA['plate_area']*100,2),'%')
print('covered', round((used+solid.intersection(OUT).area)/OUT.area*100,2),'%')
