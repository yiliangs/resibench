import json, math
from shapely.geometry import Polygon, LineString, Point, box, mapping
from shapely.ops import unary_union
from geom import OUTLINE, CORES, INPUT

def svg(layers, path, scale=14, pad=20):
    # layers: list of (geom, fill, stroke, opacity, label)
    minx,miny,maxx,maxy = OUTLINE.bounds
    W = (maxx-minx)*scale+2*pad; H=(maxy-miny)*scale+2*pad
    def T(x,y):
        return (pad+(x-minx)*scale, H-pad-(y-miny)*scale)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" style="background:#fff">']
    def poly(g, fill, stroke, op, sw=1):
        if g.is_empty: return
        geoms = list(g.geoms) if g.geom_type in ('MultiPolygon','GeometryCollection','MultiLineString') else [g]
        for gg in geoms:
            if gg.geom_type=='Polygon':
                rings=[gg.exterior]+list(gg.interiors)
                for r in rings:
                    pts=' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in r.coords)
                    out.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
            elif gg.geom_type in ('LineString','LinearRing'):
                pts=' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in gg.coords)
                out.append(f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
            elif gg.geom_type=='Point':
                x,y=T(*gg.coords[0]); out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{stroke}"/>')
    for g,fill,stroke,op,*rest in layers:
        sw = rest[0] if rest else 1
        poly(g,fill,stroke,op,sw)
    import math as _m
    for gx in range(_m.ceil(minx/5)*5, _m.floor(maxx/5)*5+1, 5):
        a=T(gx,miny); b=T(gx,maxy)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#ddd" stroke-width="0.5"/>')
        out.append(f'<text x="{a[0]:.1f}" y="{a[1]+12:.1f}" font-size="9" fill="#999">{gx}</text>')
    for gy in range(_m.ceil(miny/5)*5, _m.floor(maxy/5)*5+1, 5):
        a=T(minx,gy); b=T(maxx,gy)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#ddd" stroke-width="0.5"/>')
        out.append(f'<text x="{a[0]-14:.1f}" y="{a[1]:.1f}" font-size="9" fill="#999">{gy}</text>')
    out.append('</svg>')
    open(path,'w').write('\n'.join(out))

if __name__=='__main__':
    layers=[(OUTLINE,'#eef','#333',1,2)]
    for c,t in zip(CORES,INPUT['cores']):
        col={'staircase':'#f99','elevator':'#9cf','shaft':'#999'}[t['type']]
        layers.append((c,col,'#333',1,1))
    svg(layers,'plate.svg')
    print('wrote plate.svg')
