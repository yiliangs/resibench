import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import polygonize, unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = np.array(data['outline']); core = np.array(data['cores'][0]['polygon'])
e = core[1]-core[0]; u = e/np.linalg.norm(e); v = np.array([-u[1],u[0]])
origin = np.array([0.0,5.88])
def to_local(p):
    d=np.asarray(p)-origin; return np.stack([d@u,d@v],axis=-1)
def to_global(p):
    p=np.asarray(p); return origin+p[...,0:1]*u+p[...,1:2]*v
LO=to_local(outline); LC=to_local(core)
outline_poly=Polygon(LO); core_poly=Polygon(LC)
FAC=0.3
inner=outline_poly.buffer(-FAC,join_style=2)
cx0,cy0,cx1,cy1=core_poly.bounds
T_DEM=0.2; T_INT=0.12

walls=[]
def W(pts,t):
    p=np.array(pts,float)
    # overshoot ends so walls cross their junctions (survives 2-decimal rounding)
    d=p[-1]-p[0]; L=np.linalg.norm(d)
    if L>1e-9:
        d=d/L; p[0]=p[0]-d*0.05; p[-1]=p[-1]+d*0.05
    walls.append((p,t))
# core walls
W([[cx0,cy0],[cx0,cy1]],T_DEM); W([[cx1,cy0],[cx1,cy1]],T_DEM)
W([[cx0,cy1],[cx1,cy1]],T_DEM); W([[cx0,cy0],[cx1,cy0]],T_DEM)
# landing corridor north of core
W([[6.82,cy1],[6.82,11.6]],T_DEM)
W([[9.28,cy1],[9.28,11.6]],T_DEM)
W([[9.12,11.4],[9.28,11.4]],T_INT)
# demising unit1|unit0 below core at u=9.28 (straight line with core east)
W([[9.28,-1.5],[9.28,cy0]],T_DEM)
# ---- unit1 internal ----
W([[-0.2,6.6],[6.82,6.6]],T_INT)
W([[2.5,6.6],[2.5,11.6]],T_INT)
W([[5.0,6.6],[5.0,11.6]],T_INT)
W([[1.5,4.6],[6.82,4.6]],T_INT)
W([[1.5,3.2],[1.5,6.6]],T_INT)
W([[-0.2,3.2],[1.5,3.2]],T_INT)
W([[4.93,-1.5],[4.93,4.6]],T_INT)        # living|kitchen (+balcony|kitchen bay)
W([[2.3,0.0],[4.93,0.0]],0.2)            # unit1 balcony top
W([[6.82,-1.5],[6.82,cy0]],T_INT)        # kitchen|dining
# ---- unit0 internal ----
W([[9.28,10.0],[19.4,10.0]],T_INT)
W([[12.5,10.0],[12.5,13.7]],T_INT)
W([[15.6,10.0],[15.6,13.7]],T_INT)
W([[9.28,8.86],[19.4,8.86]],T_INT)
W([[12.6,0.5],[12.6,8.86]],T_INT)
W([[9.28,4.2],[12.6,4.2]],T_INT)         # dining|kitchen
W([[16.65,1.9],[16.65,8.86]],T_INT)
W([[16.65,5.0],[19.4,5.0]],T_INT)
W([[14.03,0.79],[16.65,0.79]],0.2)       # unit0 south balcony top

lines=[inner.boundary,core_poly.boundary]+[LineString(p) for p,t in walls]
faces=list(polygonize(unary_union(lines)))
wall_union=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in walls if t>0])

labels=[]
def L(p,ty,un=None): labels.append((np.array(p,float),ty,un))
# unit1
L([1.2,9.0],'bedroom',1); L([3.7,9.0],'bedroom',1)
L([5.9,9.6],'corridor',1)
L([0.7,5.0],'bathroom',1); L([4.0,5.6],'corridor',1)
L([3.0,2.2],'living',1); L([5.9,2.2],'kitchen',1); L([8.0,2.4],'dining',1)
L([3.6,-0.8],'balcony',1)
# public landing
L([8.0,10.0],'corridor',None)
# unit0
L([10.9,11.6],'bedroom',0); L([14.0,11.6],'bedroom',0); L([17.2,11.6],'bedroom',0)
L([13.0,9.4],'corridor',0)
L([11.0,6.5],'dining',0); L([11.0,2.5],'kitchen',0)
L([14.6,4.5],'living',0); L([17.8,6.9],'bathroom',0); L([17.8,3.5],'balcony',0)
L([15.3,0.3],'balcony',0)

# doors: (local point, width, kind)
doors=[
 ((8.05,cy1),1.0,'room'),        # stair -> landing
 ((6.82,9.6),1.0,'entrance'),    # landing -> unit1 entrance hall
 ((9.28,9.43),0.9,'entrance'),   # landing -> unit0 hall
 ((5.9,6.6),0.9,'room'),         # unit1 entrance hall -> middle hall
 ((2.0,6.6),0.8,'room'),         # bedroom1 -> hall
 ((3.7,6.6),0.8,'room'),         # bedroom2 -> hall
 ((1.5,5.6),0.8,'room'),         # bath -> hall
 ((3.0,4.6),0.9,'room'),         # living -> hall
 ((5.9,4.6),0.8,'room'),         # kitchen -> hall
 ((6.82,2.2),0.9,'room'),        # kitchen -> dining
 ((3.5,0.0),0.9,'room'),         # living -> balcony
 ((10.9,10.0),0.8,'room'),       # unit0 bedroom1 -> hall
 ((14.0,10.0),0.8,'room'),
 ((17.2,10.0),0.8,'room'),
 ((11.0,8.86),0.9,'room'),       # dining -> hall
 ((14.6,8.86),1.2,'room'),       # living -> hall
 ((17.8,8.86),0.8,'room'),       # bath -> hall
 ((11.0,4.2),0.9,'room'),        # dining -> kitchen
 ((16.65,3.5),0.9,'room'),       # living -> SE balcony
 ((15.3,0.79),0.9,'room'),       # living -> south balcony
]

def face_of(pt):
    for i,f in enumerate(faces):
        if f.covers(Point(pt)): return i,f
    return None,None

tot={}; used=set(); label_face={}
print('--- rooms ---')
for p,ty,un in labels:
    fi,face=face_of(p)
    if face is None: print('NO FACE',ty,un,p); continue
    if fi in used: print('DUP FACE',ty,un,p)
    used.add(fi); label_face[fi]=(ty,un)
    net=face.difference(wall_union).area
    # facade access: does face touch inner boundary?
    touches_facade = face.boundary.intersection(inner.boundary).length > 0.5
    print(f'{ty:9s} u={un} net={net:6.2f} facade={touches_facade} at {p}')
    if un is not None and ty!='balcony': tot[un]=tot.get(un,0)+net
print('NET TOTALS',{k:round(v,2) for k,v in tot.items()},'targets 0:100 1:81')
for i,f in enumerate(faces):
    if i not in used and f.area>0.3 and not core_poly.covers(f.representative_point()):
        print('unused face',round(f.area,2),tuple(round(c,2) for c in f.centroid.coords[0]))

print('--- doors ---')
for p,w,kind in doors:
    pt=Point(p)
    on_wall = any(LineString(pts).distance(pt)<0.02 and t>0 for pts,t in walls)
    # adjacent faces across the wall
    print(f'{kind:8s} w={w} at {p} on_wall={on_wall}')

# ---- export global JSON ----
def r2(x): return round(float(x),2)
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for pts,t in walls:
    seg=LineString(pts).intersection(outline_poly)
    if seg.is_empty: continue
    if seg.geom_type=='MultiLineString':
        seg=max(seg.geoms,key=lambda g:g.length)
    lp=np.array(seg.coords)
    g=to_global(lp)
    out['walls'].append({'path':[[r2(x),r2(y)] for x,y in g],'thickness':t})
for p,ty,un in labels:
    g=to_global(p); d={'at':[r2(g[0]),r2(g[1])],'type':ty}
    if un is not None: d['unit']=un
    out['labels'].append(d)
for p,w,kind in doors:
    g=to_global(p); out['doors'].append({'at':[r2(g[0]),r2(g[1])],'width':w,'kind':kind})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json')
