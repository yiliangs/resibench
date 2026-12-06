import json, sys
from shapely.geometry import Polygon, Point, LineString, mapping
sys.path.insert(0, '/home/agent/work/dev')
from geom import outline, cores, DATA

def svg(path, extra_polys=(), extra_lines=(), extra_pts=(), scale=18):
    minx, miny, maxx, maxy = outline.bounds
    W = (maxx-minx)*scale+40; H = (maxy-miny)*scale+40
    def T(p):
        return (round((p[0]-minx)*scale+20,1), round(H-((p[1]-miny)*scale+20),1))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:white">']
    # grid every 5 m
    import math
    for gx in range(0, int(maxx)+1, 5):
        a=T((gx,0)); b=T((gx,maxy))
        parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#ddd" stroke-width="1"/>')
        parts.append(f'<text x="{a[0]+2}" y="{H-5}" font-size="10">{gx}</text>')
    for gy in range(0, int(maxy)+1, 5):
        a=T((0,gy)); b=T((maxx,gy))
        parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#ddd" stroke-width="1"/>')
        parts.append(f'<text x="2" y="{a[1]-2}" font-size="10">{gy}</text>')
    pts = ' '.join(f'{T(p)[0]},{T(p)[1]}' for p in outline.exterior.coords)
    parts.append(f'<polygon points="{pts}" fill="#f5f5dc" stroke="black" stroke-width="2"/>')
    for c in cores:
        pts = ' '.join(f'{T(p)[0]},{T(p)[1]}' for p in c.exterior.coords)
        parts.append(f'<polygon points="{pts}" fill="#999" stroke="black" stroke-width="1"/>')
        for h in c.interiors:
            pts = ' '.join(f'{T(p)[0]},{T(p)[1]}' for p in h.coords)
            parts.append(f'<polygon points="{pts}" fill="white" stroke="black" stroke-width="1"/>')
    colors = ['#e41a1c','#377eb8','#4daf4a','#984ea3','#ff7f00','#a65628','#f781bf','#999999']
    for i,(pg,col,lab) in enumerate(extra_polys):
        pts = ' '.join(f'{T(p)[0]},{T(p)[1]}' for p in pg.exterior.coords)
        parts.append(f'<polygon points="{pts}" fill="{col}" fill-opacity="0.35" stroke="{col}" stroke-width="1.5"/>')
        if lab:
            c = T(pg.representative_point().coords[0])
            parts.append(f'<text x="{c[0]}" y="{c[1]}" font-size="13" text-anchor="middle" fill="black">{lab}</text>')
    for ln, col, w in extra_lines:
        pts = ' '.join(f'{T(p)[0]},{T(p)[1]}' for p in ln.coords)
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{w}"/>')
    for p, col, lab in extra_pts:
        c = T(p)
        parts.append(f'<circle cx="{c[0]}" cy="{c[1]}" r="4" fill="{col}"/>')
        if lab:
            parts.append(f'<text x="{c[0]+5}" y="{c[1]-5}" font-size="11" fill="{col}">{lab}</text>')
    parts.append('</svg>')
    open(path,'w').write('\n'.join(parts))

if __name__ == '__main__':
    svg('/home/agent/work/dev/base.svg')
    print('written')
