import json, math
from shapely.geometry import Polygon, Point, LineString, MultiLineString
from shapely.ops import unary_union, polygonize
import shapely.affinity as aff

INP = json.load(open('/home/agent/work/input.json'))
ANG = 36.0  # working frame: rotate world by -ANG so main dir ~ horizontal

def to_world(g):
    return aff.rotate(g, ANG, origin=(0, 0))

def to_work(g):
    return aff.rotate(g, -ANG, origin=(0, 0))

OUT = to_work(Polygon(INP['outline']))
CORES = [(c['type'], to_work(Polygon(c['polygon']))) for c in INP['cores']]

def r2(g):
    # round coords of a geometry to 2 decimals (world output)
    from shapely.ops import transform
    return transform(lambda x, y: (round(x, 2), round(y, 2)), g)

def svg(geoms, path, w=1000):
    # geoms: list of (geometry_in_work_frame, fill, stroke)
    minx, miny, maxx, maxy = OUT.bounds
    pad = 1
    minx -= pad; miny -= pad; maxx += pad; maxy += pad
    h = int(w * (maxy - miny) / (maxx - minx))
    def tx(x, y):
        return (x - minx) / (maxx - minx) * w, h - (y - miny) / (maxy - miny) * h
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="background:white">']
    from shapely.geometry import MultiPolygon, GeometryCollection
    def draw(g, fill, stroke):
        if g.is_empty: return
        if isinstance(g, (MultiPolygon, GeometryCollection)):
            for gg in g.geoms: draw(gg, fill, stroke)
            return
        if isinstance(g, Polygon):
            for ring in [g.exterior] + list(g.interiors):
                pts = ' '.join(f'{tx(x,y)[0]:.1f},{tx(x,y)[1]:.1f}' for x, y in ring.coords)
                parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
        elif isinstance(g, LineString):
            pts = ' '.join(f'{tx(x,y)[0]:.1f},{tx(x,y)[1]:.1f}' for x, y in g.coords)
            parts.append(f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="2"/>')
        elif isinstance(g, Point):
            x, y = tx(g.x, g.y)
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{stroke}"/>')
    for g, fill, stroke in geoms:
        draw(g, fill, stroke)
    # grid every 1m
    import math as m
    for gx in range(m.floor(minx), m.ceil(maxx)+1):
        x1, y1 = tx(gx, miny); x2, y2 = tx(gx, maxy)
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#eee" stroke-width="0.5"/>')
        parts.append(f'<text x="{x1+2:.1f}" y="{h-4}" font-size="10" fill="#888">{gx}</text>')
    for gy in range(m.floor(miny), m.ceil(maxy)+1):
        x1, y1 = tx(minx, gy); x2, y2 = tx(maxx, gy)
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#eee" stroke-width="0.5"/>')
        parts.append(f'<text x="2" y="{y1-2:.1f}" font-size="10" fill="#888">{gy}</text>')
    parts.append('</svg>')
    open(path, 'w').write('\n'.join(parts))

if __name__ == '__main__':
    print('work bounds', [round(v,2) for v in OUT.bounds])
    for t, c in CORES:
        print(t, [round(v,2) for v in c.bounds], 'area', round(c.area,2))
        print('  pts', [(round(x,2), round(y,2)) for x,y in c.exterior.coords])
    print('outline pts:')
    print([(round(x,2), round(y,2)) for x,y in OUT.exterior.coords])
    geoms = [(OUT, '#f5f5dc', 'black')] + [(c, '#ccc', 'black') for t, c in CORES]
    svg(geoms, '/home/agent/work/plate.svg')
    # weighted mean direction
    pts = INP['outline']; tot=0; sx=0; sy=0
    for i in range(len(pts)):
        a,b = pts[i], pts[(i+1)%len(pts)]
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        ang = math.atan2(b[1]-a[1], b[0]-a[0])
        tot += L; sx += L*math.cos(4*ang); sy += L*math.sin(4*ang)
    mean = math.degrees(math.atan2(sy, sx))/4 % 90
    print('weighted mean dir', round(mean,3))
