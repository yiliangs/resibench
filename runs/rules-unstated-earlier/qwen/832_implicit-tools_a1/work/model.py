import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
d = np.array([10.25-15.25, 6.88-0.42]); u = d/np.linalg.norm(d)
v = np.array([u[1], -u[0]])
def to_st(p):
    p = np.asarray(p, float); return np.stack([p@u, p@v], axis=-1)
def R(x0,y0,x1,y1): return box(x0,y0,x1,y1)
FAC = 0.2
plate_st = Polygon(to_st(np.array(data['outline'])))
inner = plate_st.buffer(-FAC, join_style=2)
facade_band = plate_st.difference(inner)
cores_st = [Polygon(to_st(c['polygon'])) for c in data['cores']]
core_union = unary_union(cores_st)
core_wall = core_union.buffer(0.1, join_style=2).difference(core_union)
Sleft=-10.5; Sright=17.0; Tbot=12.0; Ltop=33.5; Rtop=33.8
targets=[72,72,55,50,72,72]
allow=[4.0,4.0,3.0,2.8,4.0,4.0]
U3top=17.6; strip_top=19.15; U2top=31.83

def build(TS,LC,RC,A1,A2,U3L,U3R,CB):
    U0=unary_union([R(Sleft,U3top,LC,TS), R(Sleft,Tbot,U3L,U3top)]).intersection(inner)
    U1=unary_union([R(Sleft,TS,LC,CB), R(Sleft,CB,A1,Ltop)]).intersection(inner)
    U2=R(A1,CB,A2,U2top).intersection(inner)
    U3=unary_union([R(U3L,Tbot,U3R,U3top), R(3.05,U3top,7.6,strip_top)]).intersection(inner)
    U4=unary_union([R(U3R,Tbot,Sright,U3top), R(RC,U3top,Sright,TS)]).intersection(inner)
    U5=unary_union([R(RC,TS,Sright,CB), R(A2,CB,Sright,Rtop)]).intersection(inner)
    cells=[U0,U1,U2,U3,U4,U5]
    corr=unary_union([R(LC,17.6,-1.1,CB),R(7.6,17.6,RC,CB),
                      R(-1.1,17.6,3.05,21.2),R(LC,23.76,RC,CB)]).difference(core_union).intersection(inner)
    dem=[LineString([(LC,U3top),(LC,CB)]),LineString([(RC,U3top),(RC,CB)]),
         LineString([(Sleft,TS),(LC,TS)]),LineString([(RC,TS),(Sright,TS)]),
         LineString([(U3L,Tbot),(U3L,U3top)]),LineString([(U3R,Tbot),(U3R,U3top)]),
         LineString([(U3L,U3top),(U3R,U3top)]),
         LineString([(3.05,U3top),(3.05,strip_top)]),LineString([(3.05,strip_top),(7.6,strip_top)]),
         LineString([(LC,CB),(RC,CB)]),
         LineString([(A1,CB),(A1,U2top)]),LineString([(A2,CB),(A2,U2top)]),
         LineString([(A1,U2top),(A2,U2top)]),
         LineString([(U3R,U3top),(RC,U3top)]),LineString([(U3L,U3top),(LC,U3top)]),
        ]
    dem_band=unary_union([l.buffer(0.1,cap_style=2) for l in dem])
    obs=unary_union([facade_band,dem_band,core_union,core_wall])
    nets=[c.difference(obs).area for c in cells]
    return cells,nets,obs,corr

best=None
for TS in [22.4,22.7,23.0]:
 for LC,RC in [(-2.5,9.0),(-2.7,9.2)]:
  for CB in [24.9,25.1,25.3]:
   for A1 in [-1.0,-0.6,-0.2]:
    for A2 in [5.8,6.2,6.6]:
     for U3L,U3R in [(-2.5,7.9),(-2.2,8.2)]:
      cells,nets,obs,corr=build(TS,LC,RC,A1,A2,U3L,U3R,CB)
      est=[n-a for n,a in zip(nets,allow)]
      devs=[(e-t)/t for e,t in zip(est,targets)]
      score=max(abs(x) for x in devs)
      if best is None or score<best[0]:
        best=(score,(TS,LC,RC,A1,A2,U3L,U3R,CB),est,devs,corr.difference(obs).area)
score,p,est,devs,ca=best
print('maxdev %.3f params %s corr %.2f'%(score,p,ca))
for i,(e,t,dv) in enumerate(zip(est,targets,devs)):
    print(f'U{i} tgt {t} est {e:.2f} dev {100*dv:+.1f}%')
