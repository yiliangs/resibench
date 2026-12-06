from build import compute
import plan2  # runs compute; but we want cells
from geom import Pr, CORESr
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
import build
# re-run with chosen params by importing W,L from plan2
cells,ua,ca,cov,unl = compute(plan2.W, plan2.L, [], verbose=False)
for p,lab in cells:
    if lab and lab.get('unit') is not None:
        print('UNIT',lab['unit'],'area',round(p.area,2))
        print('  coords:', [(round(x,2),round(y,2)) for x,y in p.exterior.coords])
