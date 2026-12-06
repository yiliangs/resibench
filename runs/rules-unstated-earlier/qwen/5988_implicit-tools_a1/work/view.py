import math
from shapely.geometry import Polygon
from geo import *
from render import Canvas

def png(layout, path, sc=22, show_areas=False):
    f = layout['facade'] if layout else 0.3
    minx, miny, maxx, maxy = OUTLINE.bounds
    pad = 1.2
    W = int((maxx-minx+2*pad)*sc); H = int((maxy-miny+2*pad)*sc)
    cv = Canvas(W, H)
    def T(x, y):
        return ((x-minx+pad)*sc, (maxy+pad-y)*sc)
    def rings(p):
        return [[T(x,y) for x,y in r.coords] for r in [p.exterior]+list(p.interiors)]
    # grid
    for gx in range(0, int(maxx)+5, 5):
        cv.thick_line([T(gx,miny-pad), T(gx,maxy+pad)], 1, (235,235,235))
        cv.text(T(gx,miny-pad)[0]+2, H-14, str(gx), (150,150,150))
    for gy in range(0, int(maxy)+5, 5):
        cv.thick_line([T(minx-pad,gy), T(maxx+pad,gy)], 1, (235,235,235))
        cv.text(2, T(minx-pad,gy)[1]-12, str(gy), (150,150,150))
    cv.fill_rings(rings(OUTLINE), (247,247,247))
    fb = facade_band(f)
    for g in (fb.geoms if hasattr(fb,'geoms') else [fb]):
        cv.fill_rings(rings(g), (60,60,60))
    for c, t in zip(CORES, CORE_TYPES):
        col = {'staircase':(176,176,176),'elevator':(120,120,120),'shaft':(96,96,96)}[t]
        cv.fill_rings(rings(Polygon(c.exterior)), col)
    if layout:
        polys = spaces(layout)
        cols = [(255,217,217),(217,232,255),(217,255,217),(255,243,201),(234,217,255),(255,224,201),(217,255,243),(240,240,208)]
        lab_of = {}
        for lab in layout['labels']:
            i = label_space(polys, lab['at'])
            lab_of[i] = lab
        for i, p in enumerate(polys):
            lab = lab_of.get(i)
            fill = (255,255,255)
            if lab is not None:
                fill = cols[lab['unit'] % len(cols)] if 'unit' in lab else (201,201,201)
            cv.fill_rings(rings(p), fill)
        for w in layout['walls']:
            pts = [T(x,y) for x,y in w['path']]
            cv.thick_line(pts, max(w['thickness']*sc, 1.2), (30,30,30))
        for d in layout['doors']:
            x,y = T(*d['at'])
            col = (220,0,0) if d['kind']=='entrance' else (0,60,220)
            cv.circle(x, y, d['width']*sc/2, col, 2)
        for k, lab in enumerate(layout['labels']):
            x,y = T(*lab['at'])
            txt = lab['type'] + (f" u{lab['unit']}" if 'unit' in lab else '')
            cv.text(x-len(txt)*4, y-5, txt, (0,0,0))
            if show_areas:
                i = label_space(polys, lab['at'])
                a = polys[i].area if i is not None else 0
                cv.text(x-12, y+8, f"{a:.1f}", (120,0,0))
    cv.png(path)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        import json
        lay = json.load(open(sys.argv[1]))
        png(lay, sys.argv[2] if len(sys.argv)>2 else '/home/agent/work/plan.png', show_areas=True)
    else:
        png(None, '/home/agent/work/base.png')
