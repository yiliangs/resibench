from geo import *
from shapely.geometry import box, Polygon
from shapely.ops import transform as shp_transform
import shapely, numpy as np

def ab(g): return shapely.ops.transform(lambda x,y:(x*VA[0]+y*VA[1], x*UB[0]+y*UB[1]), g)
OUTab=ab(OUT); C0=ab(CORES[0]); C1=ab(CORES[1])
minx,miny,maxx,maxy=OUTab.bounds
# usable b band (inside facade). facade 0.3
B0=miny+0.0; B1=maxy+0.0  # we'll clip to outline anyway
STAIR0=C0; STAIR1=C1

def unit_poly(a0,a1,stair=None):
    r=box(a0,miny-1,a1,maxy+1)
    p=OUTab.intersection(r)
    if stair is not None: p=p.difference(stair)
    return p

def gross(a0,a1,stair=None): return unit_poly(a0,a1,stair).area

# end units full depth; middle wrap stairs
# search A0,A1,A2
for A0 in [-13.5,-13.0,-12.5,-12.0]:
  for A1 in [-2.5,-2.0,-1.5]:
    for A2 in [8.5,9.0,9.5,10.0]:
      g0=gross(-22.77,A0)
      g1=gross(A0,A1,STAIR0)
      g2=gross(A1,A2,STAIR1)
      g3=gross(A2,19.08)
      print(f'A0={A0} A1={A1} A2={A2}  g0={g0:.1f} g1={g1:.1f} g2={g2:.1f} g3={g3:.1f} sum={g0+g1+g2+g3:.1f}')
