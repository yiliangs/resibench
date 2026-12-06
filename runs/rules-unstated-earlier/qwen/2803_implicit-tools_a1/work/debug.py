import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, transform
exec(open('/home/agent/work/build.py').read().split("# ---- free space model")[0])
# print demising walls
print('DEMISING WALLS:')
for l,t in walls_uv:
    print('  ',[(round(a,2),round(b,2)) for a,b in l.coords],t)
facade_band=O.difference(inner)
wallbuf=unary_union([l.buffer(t/2,cap_style=2,join_style=2) for l,t in walls_xy]+[coreObst])
free=inner.difference(wallbuf)
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
comps=[c for c in comps if c.area>0.3]
comps.sort(key=lambda c:-c.area)
lab={id(c):chr(65+i) for i,c in enumerate(comps)}
xmin,ymin,xmax,ymax=O.bounds; res=0.3
for r in range(int((ymax-ymin)/res),-1,-1):
    v=ymin+(r+0.5)*res; line=''
    for c in range(int((xmax-xmin)/res)+1):
        u=xmin+(c+0.5)*res; pt=Point(u,v)
        if not O.contains(pt): ch='.'
        elif not inner.contains(pt): ch='#'
        elif coreU.contains(pt): ch='S'
        elif wallbuf.contains(pt): ch='|'
        else:
            ch='?'
            for cc in comps:
                if cc.contains(pt): ch=lab[id(cc)];break
        line+=ch
    print(f'{v:5.1f} '+line)
