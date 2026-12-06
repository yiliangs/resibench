import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
OUT = Polygon(data['outline']); lay = json.load(open('layout.json'))
TH=math.radians(35);C,S=math.cos(TH),math.sin(TH)
def xy(u,v):return (u*C-v*S,u*S+v*C)
def uv(x,y):return (x*C+y*S,-x*S+y*C)
cores=[]
for core in data['cores']:
    p=core['polygon']; cores.append((core['type'],Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)))
CORE=unary_union([p for _,p in cores])
fac=OUT.difference(OUT.buffer(-lay['facade']))

def seg_dir_at(wall, pt):
    coords=wall['path']; best=None; bd=1e9
    for i in range(len(coords)-1):
        a=coords[i]; b=coords[i+1]
        ls=LineString([a,b]); d=ls.distance(Point(pt))
        if d<bd: bd=d; best=(a,b)
    return bd, best

bands=[]
for w in lay['walls']:
    if w['thickness']>0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
W=unary_union(bands)

# cut doors
door_ok=[]
for dr in lay['doors']:
    pt=dr['at']; wdt=dr['width']
    bd=1e9; bw=None; bseg=None
    for w in lay['walls']:
        if w['thickness']<=0: continue
        d,seg=seg_dir_at(w,pt)
        if d<bd: bd=d; bw=w; bseg=seg
    if bd>0.06 or bseg is None:
        door_ok.append((pt,'NOT ON WALL',round(bd,3))); continue
    a,b=bseg; dx=b[0]-a[0]; dy=b[1]-a[1]; L=math.hypot(dx,dy); dx/=L; dy/=L
    # rectangle along wall
    nx,ny=-dy,dx; t=bw['thickness']/2+0.02
    cx,cy=pt
    p1=(cx-dx*wdt/2-nx*t, cy-dy*wdt/2-ny*t)
    p2=(cx+dx*wdt/2-nx*t, cy+dy*wdt/2-ny*t)
    p3=(cx+dx*wdt/2+nx*t, cy+dy*wdt/2+ny*t)
    p4=(cx-dx*wdt/2+nx*t, cy-dy*wdt/2+ny*t)
    cut=Polygon([p1,p2,p3,p4])
    W=W.difference(cut)
    door_ok.append((pt,'ok',round(bd,3),bw['thickness']))
for d in door_ok:
    if d[1]!='ok': print('DOOR PROBLEM', d)

free=OUT.difference(fac).difference(W).difference(CORE)
def polys(g):
    if g.geom_type=='Polygon':return[g]
    if hasattr(g,'geoms'):
        o=[]
        for x in g.geoms:o+=polys(x)
        return o
    return[]
parts=polys(free)
for zl in [LineString(w['path']) for w in lay['walls'] if w['thickness']==0]:
    new=[]
    for p in parts:
        try: new+=polys(split(p,zl))
        except Exception: new.append(p)
    parts=new
parts=[g for g in parts if g.area>0.05]

# map label -> component id
lab_comp={}
for i,l in enumerate(lay['labels']):
    P=Point(l['at'])
    for j,g in enumerate(parts):
        if g.contains(P): lab_comp[i]=j; break
    else: lab_comp[i]=-1

# adjacency via doors: which components each door connects
# sample points just off door on both sides
def comp_at(pt):
    P=Point(pt)
    for j,g in enumerate(parts):
        if g.contains(P): return j
    return -1
print('=== door connectivity ===')
adj={}
for dr in lay['doors']:
    pt=dr['at']
    bd=1e9;bseg=None
    for w in lay['walls']:
        if w['thickness']<=0:continue
        d,seg=seg_dir_at(w,pt)
        if d<bd:bd=d;bseg=seg
    if bseg is None: 
        print('door no wall',pt); continue
    a,b=bseg;dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy);dx/=L;dy/=L
    nx,ny=-dy,dx; off=0.25
    c1=comp_at((pt[0]+nx*off,pt[1]+ny*off)); c2=comp_at((pt[0]-nx*off,pt[1]-ny*off))
    def name(c):
        ls=[lay['labels'][i] for i in lab_comp if lab_comp[i]==c]
        if ls: return f"{ls[0]['type']}{ls[0].get('unit','')}"
        # core?
        if CORE.contains(Point(xy(*uv(*pt)))): return 'CORE'
        return f'comp{c}'
    print(f"{dr['kind']:8s} {str(pt):20s} {name(c1):14s} <-> {name(c2):14s}")
    adj.setdefault(c1,set()).add(c2); adj.setdefault(c2,set()).add(c1)

# unit connectivity
print('=== unit net areas (doors open) ===')
ua={}
for j,g in enumerate(parts):
    ls=[lay['labels'][i] for i in lab_comp if lab_comp[i]==j]
    if len(ls)==1 and ls[0].get('unit') is not None and ls[0]['type']!='balcony':
        un=ls[0]['unit']; ua[un]=ua.get(un,0)+g.area
print({k:round(v,2) for k,v in sorted(ua.items())})
print('components:',len(parts))
for j,g in enumerate(parts):
    ls=[lay['labels'][i] for i in lab_comp if lab_comp[i]==j]
    if len(ls)!=1:
        print(' multi/none',round(g.area,2),[(l['type'],l.get('unit')) for l in ls])
