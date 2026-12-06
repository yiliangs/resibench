import json, re
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

txt = open('/home/agent/work/prompt.md').read()
data = json.loads(re.search(r'```json\n(.*?)\n```', txt, re.S).group(1))
OUTLINE = Polygon(data['outline'])
CORES = []
for c in data['cores']:
    p = c['polygon']
    poly = Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p)
    CORES.append((c['type'], poly))

stairs = sorted([p.centroid.coords[0] for t,p in CORES if t=='staircase'], key=lambda c:c[0])
p0=np.array(stairs[0]); p2=np.array(stairs[2])
U=(p2-p0); U=U/np.linalg.norm(U)
V=np.array([U[1],-U[0]])
if V[0]<0: V=-V
ORIGIN=np.array(OUTLINE.bounds[:2])
# shifted frame S,T
SOFF=34.32; TOFF=26.72
def to_st(pts):
    pts=np.atleast_2d(np.array(pts,dtype=float))-ORIGIN
    s=pts@U; t=pts@V
    return np.stack([s+SOFF,t-TOFF],axis=1)
def to_xy(pts):
    pts=np.atleast_2d(np.array(pts,dtype=float))
    s=pts[:,0]-SOFF; t=pts[:,1]+TOFF
    xy=np.outer(s,U)+np.outer(t,V)+ORIGIN
    return xy
def st_poly_to_xy(poly):
    ext=to_xy(list(poly.exterior.coords))
    holes=[to_xy(list(h.coords)) for h in poly.interiors]
    return Polygon(ext,holes)

OUT_ST = Polygon(to_st(data['outline']))
CORES_ST = [(t, Polygon(to_st(list(p.exterior.coords)), [to_st(list(h.coords)) for h in p.interiors])) for t,p in CORES]

def render(walls=None, labels=None, doors=None, fname='/home/agent/work/view.svg', extra=None):
    # render in S,T frame; T up. scale 12 px/m
    sc=12.0
    minx,miny,maxx,maxy = OUT_ST.bounds
    W=(maxx-minx+4)*sc; H=(maxy-miny+4)*sc
    def X(x): return (x-minx+2)*sc
    def Y(y): return H-(y-miny+2)*sc
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}"><rect width="100%" height="100%" fill="white"/>']
    # grid
    for gx in range(int(minx),int(maxx)+1):
        parts.append(f'<line x1="{X(gx):.1f}" y1="{Y(miny):.1f}" x2="{X(gx):.1f}" y2="{Y(maxy):.1f}" stroke="#eee" stroke-width="1"/>')
        parts.append(f'<text x="{X(gx):.1f}" y="{Y(miny)+12:.1f}" font-size="9" fill="#999">{gx}</text>')
    for gy in range(int(miny),int(maxy)+1):
        parts.append(f'<line x1="{X(minx):.1f}" y1="{Y(gy):.1f}" x2="{X(maxx):.1f}" y2="{Y(gy):.1f}" stroke="#eee" stroke-width="1"/>')
        parts.append(f'<text x="{X(minx)-14:.1f}" y="{Y(gy)+3:.1f}" font-size="9" fill="#999">{gy}</text>')
    def pts_attr(coords):
        return ' '.join(f'{X(x):.2f},{Y(y):.2f}' for x,y in coords)
    parts.append(f'<polygon points="{pts_attr(list(OUT_ST.exterior.coords))}" fill="#f7f7f7" stroke="black" stroke-width="2"/>')
    for t,p in CORES_ST:
        col={'staircase':'#c9d6ff','elevator':'#ffd9b3','shaft':'#d9d9d9'}[t]
        parts.append(f'<polygon points="{pts_attr(list(p.exterior.coords))}" fill="{col}" stroke="#333" stroke-width="1.5"/>')
        c=p.centroid.coords[0]
        parts.append(f'<text x="{X(c[0]):.1f}" y="{Y(c[1]):.1f}" font-size="9" text-anchor="middle" fill="#333">{t[:5]}</text>')
    if walls:
        for w in walls:
            th=w['thickness']; path=w['path']
            stpath=to_st(path)
            parts.append(f'<polyline points="{pts_attr(stpath)}" fill="none" stroke="#222" stroke-width="{max(th*sc,0.8):.2f}" stroke-linecap="butt"/>')
    if extra:
        for poly,col in extra:
            parts.append(f'<polygon points="{pts_attr(list(poly.exterior.coords))}" fill="{col}" fill-opacity="0.35" stroke="none"/>')
    if doors:
        for d in doors:
            x,y=to_st([d['at']])[0]
            parts.append(f'<circle cx="{X(x):.2f}" cy="{Y(y):.2f}" r="{d["width"]*sc/2:.2f}" fill="none" stroke="red" stroke-width="1.5"/>')
    if labels:
        for l in labels:
            x,y=to_st([l['at']])[0]
            txt2=l['type'][:4]+(str(l['unit']) if 'unit' in l else '')
            parts.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="10" text-anchor="middle" fill="#006600">{txt2}</text>')
    parts.append('</svg>')
    open(fname,'w').write(''.join(parts))

if __name__=='__main__':
    np.set_printoptions(precision=2,suppress=True)
    print('OUT_ST bounds',OUT_ST.bounds)
    render(fname='/home/agent/work/base.svg')
    print('wrote base.svg')
