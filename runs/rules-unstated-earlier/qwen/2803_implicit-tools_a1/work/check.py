import json, math, sys
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, transform
exec(open('/home/agent/work/build.py').read().split("# ---- free space model")[0])
wb=unary_union([l.buffer(t/2,cap_style=2,join_style=2) for l,t in allw]+[coreObst])
freeUV=inner.difference(wb)
comps=[c for c in (freeUV.geoms if freeUV.geom_type=='MultiPolygon' else [freeUV]) if c.area>0.2]
comps.sort(key=lambda c:-c.area)
lab={i:chr(65+i) for i in range(len(comps))}
def comp_at(u,v):
    p=Point(u,v)
    for i,c in enumerate(comps):
        if c.contains(p): return i
    return -1
if 'map' in sys.argv:
    xmin,ymin,xmax,ymax=O.bounds;res=0.25
    for rr in range(int((ymax-ymin)/res),-1,-1):
        v=ymin+(rr+0.5)*res;line=''
        for cc in range(int((xmax-xmin)/res)+1):
            u=xmin+(cc+0.5)*res;pt=Point(u,v)
            if not O.contains(pt):ch='.'
            elif not inner.contains(pt):ch='#'
            elif coreObst.contains(pt):ch='S'
            elif wb.contains(Point(u,v)):ch='+'
            else:
                ch='?'
                for i,c in enumerate(comps):
                    if c.contains(pt):ch=lab[i];break
            line+=ch
        print(f'{v:5.1f} '+line)
else:
    for i,c in enumerate(comps):
        cen=c.representative_point();b=c.bounds
        print(lab[i],f'area={c.area:6.2f} uv=({cen.x:5.2f},{cen.y:5.2f}) bounds_u({b[0]:.1f},{b[2]:.1f}) v({b[1]:.1f},{b[3]:.1f})')
    print('ncomps',len(comps),'free',round(freeUV.area,2))
