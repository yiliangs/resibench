import json, sys
from geom import *
from eval import build
from shapely.geometry import Point

layout=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
facade_band,wbufs,polys,solids=build(layout)
# SVG in frame coords for readability: transform xy->frame
def fr(p):
    s,t=to_frame(p); return (s,t)
xmin=-2;xmax=44;ymin=-2;ymax=16
W=1100;H=420
def X(s): return (s-xmin)/(xmax-xmin)*W
def Y(t): return H-(t-ymin)/(ymax-ymin)*H
def path_xy(coords):
    pts=[fr(c) for c in coords]
    return 'M '+' L '.join(f'{X(s):.1f},{Y(t):.1f}' for s,t in pts)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
svg.append(f'<rect width="{W}" height="{H}" fill="white"/>')
# outline
svg.append(f'<path d="{path_xy(list(OUTLINE.exterior.coords))} Z" fill="#f4f4f4" stroke="black" stroke-width="1"/>')
# facade band
for g in ([facade_band] if facade_band.geom_type=='Polygon' else facade_band.geoms):
    svg.append(f'<path d="{path_xy(list(g.exterior.coords))} Z" fill="#cccccc" stroke="none"/>')
# cores
for c in CORES:
    svg.append(f'<path d="{path_xy(list(c.exterior.coords))} Z" fill="#b0b0b0" stroke="black" stroke-width="0.5"/>')
# walls
for w in layout['walls']:
    col='red' if w['thickness']>0 else 'blue'
    svg.append(f'<path d="{path_xy(w["path"])}" fill="none" stroke="{col}" stroke-width="{max(w["thickness"]*18,0.6):.1f}"/>')
# free polys faint
for p in polys:
    svg.append(f'<path d="{path_xy(list(p.exterior.coords))} Z" fill="none" stroke="#00aa00" stroke-width="0.4"/>')
# labels
for lab in layout['labels']:
    s,t=fr(lab['at'])
    svg.append(f'<circle cx="{X(s):.1f}" cy="{Y(t):.1f}" r="2" fill="black"/>')
    txt=lab['type'][:4]+(str(lab['unit']) if 'unit' in lab else 'P')
    svg.append(f'<text x="{X(s)+3:.1f}" y="{Y(t)-3:.1f}" font-size="9" fill="black">{txt}</text>')
# doors
for d in layout['doors']:
    s,t=fr(d['at'])
    svg.append(f'<circle cx="{X(s):.1f}" cy="{Y(t):.1f}" r="3" fill="none" stroke="orange" stroke-width="1.5"/>')
# grid
for s in range(0,44,2):
    svg.append(f'<line x1="{X(s):.1f}" y1="0" x2="{X(s):.1f}" y2="{H}" stroke="#eee" stroke-width="0.5"/>')
    svg.append(f'<text x="{X(s):.1f}" y="{H-2}" font-size="8" fill="#999">{s}</text>')
for t in range(0,16,2):
    svg.append(f'<line x1="0" y1="{Y(t):.1f}" x2="{W}" y2="{Y(t):.1f}" stroke="#eee" stroke-width="0.5"/>')
    svg.append(f'<text x="2" y="{Y(t):.1f}" font-size="8" fill="#999">{t}</text>')
svg.append('</svg>')
open('view.svg','w').write('\n'.join(svg))
print('free polys',len(polys),'areas',sorted([round(p.area,1) for p in polys],reverse=True)[:15])
print('wrote view.svg')
