import json, numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from geom import D, uv, xy, a, b, O

outline = Polygon(D['outline'])
cores = [Polygon(c['polygon']) for c in D['cores']]
core_union = unary_union(cores)
print('perimeter', round(outline.length,2), 'area', round(outline.area,2))
print('core total', round(core_union.area,2))

# transform outline & cores into uv space polygon for easy slab cuts
def to_uv_poly(poly):
    return Polygon([uv(p) for p in poly.exterior.coords])
OU = to_uv_poly(outline)
CU = unary_union([to_uv_poly(c) for c in cores])

def slab(u0,u1):
    s = OU.intersection(box(u0,-10,u1,20))
    return s.area

def slab_net(u0,u1):
    s = OU.intersection(box(u0,-10,u1,20)).difference(CU)
    return s.area

# candidate boundaries
print('--- full width slabs (gross / minus cores) ---')
bounds = [0,7.46,10.4,17.5,24.65,27.61,35,42.22,45.2,52.6]
for i in range(len(bounds)-1):
    u0,u1=bounds[i],bounds[i+1]
    print(f'u[{u0:6.2f},{u1:6.2f}] len={u1-u0:5.2f} gross={slab(u0,u1):7.2f} net={slab_net(u0,u1):7.2f}')

print('--- end units ---')
print('U_A u[0,7.46]', round(slab_net(0,7.46),2))
print('U_F u[45.2,52.6]', round(slab_net(45.2,52.6),2))
print('middle total u[10.4,42.22] minus stair2', round(slab_net(10.4,42.22),2))
