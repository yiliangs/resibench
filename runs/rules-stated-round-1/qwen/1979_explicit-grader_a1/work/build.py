import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) for c in data['cores']]

# main direction
edges = list(zip(data['outline'], data['outline'][1:]+data['outline'][:1]))
num=den=0.0
for a,b in edges:
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    if 27<ang<38:
        num+=ang*L; den+=L
THETA=math.radians(num/den)
CT,ST=math.cos(THETA),math.sin(THETA)
def rot(p): return (p[0]*CT+p[1]*ST, -p[0]*ST+p[1]*CT)
def unrot(p): return (round(p[0]*CT-p[1]*ST,2), round(p[0]*ST+p[1]*CT,2))
print('theta deg', math.degrees(THETA))

def rb(poly):
    return [rot(p) for p in poly.exterior.coords]
core_rot=[Polygon(rb(c)) for c in CORES]
for i,c in enumerate(core_rot):
    print('core',i,data['cores'][i]['type'],[tuple(round(v,2) for v in p) for p in c.exterior.coords])

FACADE=0.3
walls=[]  # (path_rot, thickness)
labels=[] # (s,t,type,unit)
doors=[]  # (s,t,width,kind)

def W(pts,th): walls.append((pts,th))
def L(s,t,ty,u=None): labels.append((s,t,ty,u))
def D(s,t,w,k): doors.append((s,t,w,k))

# ---------------- UNIT 0 (north, t>6.55) ----------------
# demising + staircase north wall
W([(12.05,6.66),(23.15,6.66)],0.2)
# staircase west wall (unit1 side) and south wall
W([(17.84,3.79),(17.84,6.66)],0.2)
W([(17.84,3.79),(22.78,3.79)],0.2)
# unit0 internal
W([(16.0,6.55),(16.0,11.84)],0.12)          # bed2 | corridor
W([(17.84,8.34),(17.84,11.84)],0.12)        # corridor | bath
W([(17.84,8.24),(22.94,8.24)],0.2)          # hall north / shaft4 engulf
W([(12.05,11.84),(23.15,11.84)],0.24)       # living/kitchen south (wall B)
W([(12.05,11.66),(13.67,11.66)],0.12)       # shaft2 pocket top
W([(13.61,9.69),(13.61,11.72)],0.12)        # shaft2 pocket east
W([(12.05,9.69),(13.67,9.69)],0.12)         # shaft2 pocket south
W([(18.3,11.6),(18.3,14.7)],0.16)           # kitchen | living
W([(18.3,14.6),(18.3,19.0)],0.15)           # living | bed1
W([(18.3,14.6),(23.15,14.6)],0.12)          # kitchen | bed1
W([(13.62,16.93),(13.62,19.0)],0.12)        # shaft1 pocket east
W([(12.05,16.93),(13.68,16.93)],0.12)       # shaft1 pocket south
W([(22.15,16.62),(22.15,19.0)],0.12)        # shaft6 pocket west
W([(22.09,16.62),(23.15,16.62)],0.12)       # shaft6 pocket south
W([(21.59,9.97),(21.59,11.96)],0.12)        # shaft8 pocket west
W([(21.53,9.97),(22.94,9.97)],0.12)         # shaft8 pocket south
W([(20.02,8.34),(20.02,11.84)],0.12)        # bath | store

L(15.0,15.5,'living',0)
L(20.5,13.2,'kitchen',0)
L(20.0,17.5,'bedroom',0)
L(14.5,8.0,'bedroom',0)
L(16.9,9.5,'corridor',0)
L(18.9,10.0,'bathroom',0)
L(20.8,9.0,'storeroom',0)

D(20.8,6.66,1.0,'entrance')
D(16.9,11.84,1.2,'room')     # corridor -> living
D(16.0,8.5,0.9,'room')       # corridor -> bed2
D(17.84,10.0,0.9,'room')     # corridor -> bath
D(19.0,8.24,0.9,'room')      # hall -> bath
D(18.3,16.5,0.9,'room')      # living -> bed1
D(18.3,13.2,0.9,'room')      # living -> kitchen
D(21.0,11.84,0.8,'room')     # kitchen -> store

# ---------------- UNIT 1 (south) ----------------
W([(15.9,0.7),(15.9,6.55)],0.12)            # living | vhall
W([(12.05,0.7),(15.9,0.7)],0.12)            # living south
W([(17.84,-1.54),(17.84,0.7)],0.12)         # vhall ext | kitchen
W([(17.84,0.7),(22.78,0.7)],0.12)           # bath south / kitchen north
W([(21.0,-1.54),(21.0,0.7)],0.12)           # kitchen | eaststore
W([(13.0,-1.54),(24.5,-1.54)],0.12)         # hhall north (full, door to vhall)
W([(13.0,-2.94),(24.5,-2.94)],0.12)         # hhall south / bedrooms north
W([(23.11,-1.54),(23.11,0.7)],0.12)         # eaststore east / shaft7 pocket
W([(17.84,0.7),(17.84,3.79)],0.12)          # bath1 west (to vhall)
W([(20.2,0.7),(20.2,3.79)],0.12)            # bath1 | bath2
W([(18.0,-8.4),(18.0,-2.94)],0.15)          # bed1 | bed2
W([(21.3,-8.4),(21.3,-2.94)],0.15)          # bed2 | bed3
W([(15.13,-8.4),(15.13,-6.59)],0.12)        # shaft5 pocket east
W([(13.0,-6.59),(15.19,-6.59)],0.12)        # shaft5 pocket north
W([(23.67,-8.4),(23.67,-6.29)],0.12)        # shaft3 pocket west
W([(23.61,-6.29),(24.5,-6.29)],0.12)        # shaft3 pocket north

L(13.8,3.5,'living',1)
L(16.8,4.5,'corridor',1)
L(19.3,-0.4,'kitchen',1)
L(18.0,-2.2,'corridor',1)
L(19.0,2.2,'bathroom',1)
L(21.4,2.2,'bathroom',1)
L(22.0,-0.4,'storeroom',1)
L(16.5,-5.5,'bedroom',1)
L(19.6,-5.5,'bedroom',1)
L(22.8,-5.0,'bedroom',1)

D(17.84,5.5,1.0,'entrance')
D(15.9,4.5,0.9,'room')      # vhall -> living
D(17.84,-0.4,0.9,'room')    # vhall ext -> kitchen
D(17.84,2.2,0.9,'room')     # vhall -> bath1
D(20.2,2.2,0.9,'room')      # bath1 -> bath2
D(22.0,-1.54,0.8,'room')    # hhall -> eaststore
D(16.8,-1.54,0.9,'room')    # vhall -> hhall
D(14.8,-2.94,0.9,'room')    # hhall -> bed1
D(16.5,-2.94,0.9,'room')    # hhall -> bed1 (second link near west end)
D(19.6,-2.94,0.9,'room')    # hhall -> bed2
D(22.5,-2.94,0.9,'room')    # hhall -> bed3

# build output
out={'facade':FACADE,
     'walls':[{'path':[unrot(p) for p in pts],'thickness':th} for pts,th in walls],
     'labels':[{'at':unrot((s,t)),**({'type':ty} if u is None else {'type':ty,'unit':u})} for s,t,ty,u in labels],
     'doors':[{'at':unrot((s,t)),'width':w,'kind':k} for s,t,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))

# ---------------- simulate ----------------
inner=OUT.buffer(-FACADE,join_style=2)
bands=[LineString([unrot(p) for p in pts]).buffer(th/2,cap_style=2) for pts,th in walls if th>0]
wb=unary_union(bands)
free=inner.difference(wb).difference(unary_union(CORES))
# split along zero-thickness walls (thin cut to separate components)
for pts,th in walls:
    if th==0:
        ln=LineString([unrot(p) for p in pts])
        free=free.difference(ln.buffer(0.003,cap_style=2))
comps=[g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>0.05]
print('n comps',len(comps))
lab=[]
for s,t,ty,u in labels:
    p=Point(unrot((s,t)))
    hit=[i for i,c in enumerate(comps) if c.contains(p)]
    lab.append((ty,u,hit[0] if hit else -1))
    if not hit: print('LABEL MISS',ty,u,(s,t))
assigned={}
for ty,u,i in lab:
    if i>=0: assigned.setdefault(i,[]).append((ty,u))
net={0:0.0,1:0.0}
unused=0.0
for i,c in enumerate(comps):
    a=assigned.get(i)
    b=tuple(round(v,1) for v in c.bounds)
    if a:
        ty,u=a[0]
        if u is not None: net[u]+=c.area
        print('comp %2d area %6.2f  %s unit %s  bounds %s'%(i,c.area,ty,u,b))
    else:
        unused+=c.area
        print('comp %2d area %6.2f  UNUSED  bounds %s'%(i,c.area,b))
print('NET unit0 %.2f (91.8-112.2)  unit1 %.2f (104.4-127.6)'%(net[0],net[1]))
print('coverage %.1f%%'%(100*(1-unused/OUT.area)))

# svg
import html
def svgpoly(poly,fill,stroke='none',op=1.0):
    pts=' '.join('%.2f,%.2f'%(x*20,600-y*20) for x,y in poly.exterior.coords)
    return '<polygon points="%s" fill="%s" stroke="%s" fill-opacity="%f"/>'%(pts,fill,stroke,op)
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="560" height="620" viewBox="-10 -20 560 620">']
svg.append(svgpoly(OUT,'#eee'))
colors={'living':'#f4d35e','kitchen':'#ee964b','bedroom':'#a8dadc','bathroom':'#457b9d','corridor':'#ccc','storeroom':'#b5838d'}
for i,c in enumerate(comps):
    a=assigned.get(i)
    col=colors.get(a[0][0],'#fff') if a else '#ff0000'
    svg.append(svgpoly(c,col,'#333',0.8))
for c in CORES: svg.append(svgpoly(c,'#222'))
for pts,th in walls:
    if th>0:
        b=LineString([unrot(p) for p in pts]).buffer(th/2,cap_style=2)
        svg.append(svgpoly(b,'#000'))
for s,t,ty,u in labels:
    x,y=unrot((s,t)); svg.append('<circle cx="%.1f" cy="%.1f" r="3" fill="green"/>'%(x*20,600-y*20))
for s,t,w,k in doors:
    x,y=unrot((s,t)); svg.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>'%(x*20,600-y*20,'red' if k=='entrance' else 'blue'))
svg.append('</svg>')
open('/home/agent/work/plan.svg','w').write(''.join(svg))
print('svg written')
