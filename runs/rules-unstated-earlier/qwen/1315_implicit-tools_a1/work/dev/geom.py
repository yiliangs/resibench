import json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/dev/input.json'))
OUT = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) for c in DATA['cores']]

def inner(facade=0.3):
    return OUT.buffer(-facade)

def svg(path, walls=None, labels=None, doors=None, facade=0.3, scale=22):
    minx, miny, maxx, maxy = OUT.bounds
    W = int((maxx-minx)*scale)+40; H = int((maxy-miny)*scale)+40
    def T(p):
        return (round((p[0]-minx)*scale+20,1), round(H-20-(p[1]-miny)*scale,1))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:white">']
    # grid
    for gx in range(0, int(maxx)+1):
        a=T((gx,0)); b=T((gx,maxy))
        s.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#eee" stroke-width="1"/>')
        if gx%5==0: s.append(f'<text x="{a[0]}" y="{H-5}" font-size="10" fill="#888">{gx}</text>')
    for gy in range(0, int(maxy)+1):
        a=T((0,gy)); b=T((maxx,gy))
        s.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#eee" stroke-width="1"/>')
        if gy%5==0: s.append(f'<text x="2" y="{a[1]}" font-size="10" fill="#888">{gy}</text>')
    pts=' '.join(f'{T(p)[0]},{T(p)[1]}' for p in OUT.exterior.coords)
    s.append(f'<polygon points="{pts}" fill="#f7f7f7" stroke="black" stroke-width="2"/>')
    ip = inner(facade)
    for g in (ip.geoms if ip.geom_type=='MultiPolygon' else [ip]):
        pts=' '.join(f'{T(p)[0]},{T(p)[1]}' for p in g.exterior.coords)
        s.append(f'<polygon points="{pts}" fill="none" stroke="#bbb" stroke-width="1" stroke-dasharray="3,3"/>')
    for c in CORES:
        pts=' '.join(f'{T(p)[0]},{T(p)[1]}' for p in c.exterior.coords)
        s.append(f'<polygon points="{pts}" fill="#ffd" stroke="#a80" stroke-width="2"/>')
    if walls:
        for w in walls:
            ls = LineString(w['path'])
            t = w['thickness']
            if t>0:
                band = ls.buffer(t/2, cap_style=2, join_style=2)
                for g in (band.geoms if band.geom_type=='MultiPolygon' else [band]):
                    pts=' '.join(f'{T(p)[0]},{T(p)[1]}' for p in g.exterior.coords)
                    s.append(f'<polygon points="{pts}" fill="#444" stroke="none"/>')
            else:
                pts=' '.join(f'{T(p)[0]},{T(p)[1]}' for p in w['path'])
                s.append(f'<polyline points="{pts}" fill="none" stroke="#4a4" stroke-width="1.5" stroke-dasharray="4,3"/>')
    if doors:
        for d in doors:
            x,y=T(d['at'])
            col = '#d00' if d['kind']=='entrance' else '#08d'
            s.append(f'<circle cx="{x}" cy="{y}" r="{d["width"]*scale/2}" fill="none" stroke="{col}" stroke-width="2"/>')
    if labels:
        for l in labels:
            x,y=T(l['at'])
            u = l.get('unit','P')
            s.append(f'<text x="{x}" y="{y}" font-size="11" fill="#06c" text-anchor="middle">{l["type"][:4]}{u}</text>')
    s.append('</svg>')
    open(path,'w').write('\n'.join(s))

if __name__ == '__main__':
    svg('/home/agent/work/dev/plate.svg')
    inn = inner()
    from shapely.geometry import box
    left = inn.intersection(box(-1,-1,13.2,40))
    right = inn.intersection(box(13.2,-1,40,40))
    print('left wing inner', round(left.area,2), 'right wing inner', round(right.area,2))
    cu = unary_union(CORES)
    print('left minus cores', round(left.difference(cu).area,2), 'right minus cores', round(right.difference(cu).area,2))
    # horizontal slices of left wing
    for y0,y1 in [(2,9.3),(9.3,13.3),(13.3,17.8),(17.8,22.5),(22.5,25.5),(25.5,29.8),(29.8,33),(33,37.9)]:
        r = inn.intersection(box(-1,y0,13.2,y1)).difference(cu)
        print(f'left y{y0}-{y1}: {r.area:.1f}')
    for x0,x1 in [(13.2,16),(16,20),(20,24),(24,28),(28,31),(31,35),(35,39.2)]:
        r = inn.intersection(box(x0,-1,x1,40)).difference(cu)
        print(f'right x{x0}-{x1}: {r.area:.1f}')
