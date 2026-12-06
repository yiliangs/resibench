import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
d = np.array([10.08-17.9, 25.83-11.39]); d = d/np.linalg.norm(d)
u = d; v = np.array([u[1], -u[0]])
def st(p):
    p = np.array(p); return (float(p@u), float(p@v))
def xy(s,t):
    p = s*u + t*v; return (float(p[0]), float(p[1]))

FAC = 0.2
inner = outline.buffer(-FAC, join_style=2)
facade_band = outline.difference(inner)
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])
free = inner.difference(cores)
print('facade band', facade_band.area, 'cores', cores.area, 'free', free.area)
print('free geom type', free.geom_type, 'n parts', len(getattr(free,'geoms',[free])))

# render free floor + cores in st frame as SVG
def to_st_geom(g):
    if g.geom_type=='Polygon':
        ext=[st(p) for p in g.exterior.coords]
        holes=[[st(p) for p in h.coords] for h in g.interiors]
        return Polygon(ext, holes)
    if g.geom_type=='MultiPolygon':
        return MultiPolygon([to_st_geom(p) for p in g.geoms])
    return g

free_st = to_st_geom(free)
cores_st = to_st_geom(cores)
minx,miny,maxx,maxy = free_st.bounds
W=1400; sc=W/(maxx-minx+2); H=int((maxy-miny+2)*sc)
def svgpt(p): return ( (p[0]-minx+1)*sc, H-(p[1]-miny+1)*sc )
parts=[]
parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">')
parts.append(f'<rect width="{W}" height="{H}" fill="white"/>')
for g in getattr(free_st,'geoms',[free_st]):
    pts=' '.join('%.1f,%.1f'%svgpt(p) for p in g.exterior.coords)
    parts.append(f'<polygon points="{pts}" fill="#cde" stroke="#369" stroke-width="1"/>')
for g in getattr(cores_st,'geoms',[cores_st]):
    pts=' '.join('%.1f,%.1f'%svgpt(p) for p in g.exterior.coords)
    parts.append(f'<polygon points="{pts}" fill="#999" stroke="#333" stroke-width="1"/>')
# grid every 1 m in s,t
for s in range(int(minx), int(maxx)+2):
    a=svgpt((s,miny-1)); b=svgpt((s,maxy+1))
    parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#eee" stroke-width="0.5"/>')
    parts.append(f'<text x="{a[0]+2}" y="{H-5}" font-size="10">{s}</text>')
for t in range(int(miny), int(maxy)+2):
    a=svgpt((minx-1,t)); b=svgpt((maxx+1,t))
    parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#eee" stroke-width="0.5"/>')
    parts.append(f'<text x="2" y="{a[1]-2}" font-size="10">{t}</text>')
parts.append('</svg>')
open('/home/agent/work/free.svg','w').write('\n'.join(parts))
print('wrote free.svg')
for i,g in enumerate(getattr(free_st,'geoms',[free_st])):
    print(i, 'area %.2f'%g.area, 'bounds', tuple(round(x,2) for x in g.bounds))
