import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
th = math.atan2(-0.29, 1.0)
deg = math.degrees(th)
# rotate by -th so bar axis -> x
ro = affinity.rotate(outline, -deg, origin=(0,0))
cores = [affinity.rotate(Polygon(c['polygon']), -deg, origin=(0,0)) for c in data['cores']]

def svg(geoms, fname, w=1600):
    minx, miny, maxx, maxy = ro.bounds
    pad = 1.0
    minx-=pad; miny-=pad; maxx+=pad; maxy+=pad
    h = int(w*(maxy-miny)/(maxx-minx))
    def T(p):
        x,y=p
        return ( (x-minx)/(maxx-minx)*w, h-(y-miny)/(maxy-miny)*h )
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="background:white">']
    def poly(p, fill, stroke='black', sw=1, op=1.0):
        pts=' '.join('%.1f,%.1f'%T(q) for q in p.exterior.coords)
        parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
        for hole in p.interiors:
            pts=' '.join('%.1f,%.1f'%T(q) for q in hole.coords)
            parts.append(f'<polygon points="{pts}" fill="white" stroke="{stroke}" stroke-width="{sw}"/>')
    poly(ro,'#f5f5dc')
    for c in cores: poly(c,'#cccccc')
    for g,col in geoms:
        if g.geom_type=='Polygon': poly(g,col,op=0.5)
        elif g.geom_type=='MultiPolygon':
            for p in g.geoms: poly(p,col,op=0.5)
        elif g.geom_type=='LineString':
            pts=' '.join('%.1f,%.1f'%T(q) for q in g.coords)
            parts.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"/>')
    # grid every 5m in rotated frame
    import numpy as np
    for u in range(-5,65,5):
        a=T((u,miny)); b=T((u,maxy))
        parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#ddd" stroke-width="0.5"/>')
        parts.append(f'<text x="{a[0]+2}" y="{h-5}" font-size="10" fill="#888">{u}</text>')
    for v in range(15,40,5):
        a=T((minx,v)); b=T((maxx,v))
        parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#ddd" stroke-width="0.5"/>')
        parts.append(f'<text x="2" y="{a[1]-2}" font-size="10" fill="#888">{v}</text>')
    parts.append('</svg>')
    open(fname,'w').write('\n'.join(parts))

svg([], '/home/agent/work/plan0.svg')

# region areas
facade = 0.3
inner = ro.buffer(-facade)
usable = inner.difference(unary_union(cores))
print('inner %.2f usable %.2f' % (inner.area, usable.area))
# left block vs main bar split at u=13.65
for name, bx in [('left', box(-6,16,13.65,37)), ('main', box(13.65,16,62,37))]:
    print(name, 'usable %.2f' % usable.intersection(bx).area)
# core rotated polys detail
for i,c in enumerate(cores):
    print(i, data['cores'][i]['type'], [(round(x,2),round(y,2)) for x,y in c.exterior.coords])
print('outline rotated verts:')
print([(round(x,2),round(y,2)) for x,y in ro.exterior.coords])
