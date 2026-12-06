import json, math, sys
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from geom import to_local, to_global, loutline, cores, outline

def poly_svg_coords(poly):
    return ' '.join('%.3f,%.3f' % p for p in poly.exterior.coords)

def render(layout_local, fname):
    # layout_local: dict with walls (local paths), labels (local at), doors (local at)
    minx, miny, maxx, maxy = loutline.bounds
    pad = 1.0
    W = (maxx-minx)+2*pad; H = (maxy-miny)+2*pad
    scale = 28
    def tx(p):
        return ((p[0]-minx+pad)*scale, (maxy-p[1]+pad)*scale)
    parts = []
    parts.append('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W*scale, H*scale, W*scale, H*scale))
    parts.append('<rect width="100%%" height="100%%" fill="white"/>')
    # outline
    pts = ' '.join('%.2f,%.2f' % tx(p) for p in loutline.exterior.coords)
    parts.append('<polygon points="%s" fill="#f4f4f4" stroke="black" stroke-width="2"/>' % pts)
    # facade band (approx): outline minus eroded
    fac = layout_local.get('facade', 0.25)
    inner = loutline.buffer(-fac)
    if not inner.is_empty:
        band = loutline.difference(inner)
        for g in (band.geoms if band.geom_type=='MultiPolygon' else [band]):
            pts = ' '.join('%.2f,%.2f' % tx(p) for p in g.exterior.coords)
            parts.append('<polygon points="%s" fill="#cccccc"/>' % pts)
    # cores
    for c in cores:
        lp = c['local']
        col = {'staircase':'#ffd9b3','elevator':'#d9b3ff','shaft':'#b3d9ff'}[c['type']]
        pts = ' '.join('%.2f,%.2f' % tx(p) for p in lp.exterior.coords)
        parts.append('<polygon points="%s" fill="%s" stroke="#888" stroke-width="1"/>' % (pts, col))
        for h in lp.interiors:
            pts = ' '.join('%.2f,%.2f' % tx(p) for p in h.coords)
            parts.append('<polygon points="%s" fill="white" stroke="#888"/>' % pts)
    # walls
    for w in layout_local.get('walls', []):
        path = w['path']; t = w['thickness']
        pts = ' '.join('%.2f,%.2f' % tx(p) for p in path)
        sw = max(t*scale, 1)
        parts.append('<polyline points="%s" fill="none" stroke="#333" stroke-width="%.2f" stroke-linecap="square"/>' % (pts, sw))
    # doors
    for d in layout_local.get('doors', []):
        x,y = tx(d['at'])
        col = 'red' if d['kind']=='entrance' else 'green'
        parts.append('<circle cx="%.2f" cy="%.2f" r="4" fill="%s"/>' % (x,y,col))
    # labels
    for l in layout_local.get('labels', []):
        x,y = tx(l['at'])
        txt = l['type'][:4] + (str(l['unit']) if 'unit' in l else '')
        parts.append('<text x="%.2f" y="%.2f" font-size="11" text-anchor="middle" fill="blue">%s</text>' % (x,y,txt))
    # grid every 1m local
    import math as _m
    for gx in range(_m.floor(minx), _m.ceil(maxx)+1):
        x1,y1 = tx((gx,miny)); x2,y2 = tx((gx,maxy))
        parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#eee" stroke-width="1"/>'%(x1,y1,x2,y2))
        parts.append('<text x="%.1f" y="%.1f" font-size="9" fill="#aaa">%d</text>'%(x1+2,y2-2,gx))
    for gy in range(_m.floor(miny), _m.ceil(maxy)+1):
        x1,y1 = tx((minx,gy)); x2,y2 = tx((maxx,gy))
        parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#eee" stroke-width="1"/>'%(x1,y1,x2,y2))
        parts.append('<text x="%.1f" y="%.1f" font-size="9" fill="#aaa">%d</text>'%(x1+2,y1-2,gy))
    parts.append('</svg>')
    open(fname,'w').write('\n'.join(parts))

if __name__ == '__main__':
    render({'facade':0.25,'walls':[],'labels':[],'doors':[]}, '/home/agent/work/base.svg')
    print('wrote base.svg')
