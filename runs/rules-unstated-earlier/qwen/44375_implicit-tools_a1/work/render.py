from shapely.geometry import LineString
from shapely.ops import unary_union
from geom import OUTLINE, CORES, usable
from raster import Canvas

def render(layout=None, fname='/home/agent/work/view.png', facade=0.3, ppm=24):
    cv = Canvas(OUTLINE.bounds, ppm=ppm, bg=(245,240,230))
    cv.fill_poly(usable(facade), (255,255,255))
    for c in CORES:
        cv.fill_poly(c, (185,185,185))
    if layout:
        for w in layout.get('walls', []):
            t = w['thickness']
            if t > 0:
                cv.fill_poly(LineString(w['path']).buffer(t/2, cap_style=2, join_style=2), (60,60,60))
            else:
                cv.stroke(w['path'], 0.04, (0,170,0))
        for d in layout.get('doors', []):
            x,y = d['at']
            col = (200,0,0) if d['kind']=='entrance' else (0,90,200)
            cv.circle(x,y,d['width']/2, col)
        for lb in layout.get('labels', []):
            x,y = lb['at']
            cv.circle(x,y,0.1,(255,140,0),fill=True)
            tag = lb['type'][:1].upper() + str(lb.get('unit',''))
            cv.text(x+0.2, y-0.2, tag, (0,0,0))
    cv.save(fname)

if __name__ == '__main__':
    render()
    print('wrote view.png')
