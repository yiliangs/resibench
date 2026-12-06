from validate import *
S=14
minx,miny,maxx,maxy=OUTLINE.bounds
W=(maxx-minx)*S+40; H=(maxy-miny)*S+40
def X(x): return (x-minx)*S+20
def Y(y): return H-((y-miny)*S+20)
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:#fff">']
# outline
pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in OUTLINE.exterior.coords)
parts.append(f'<polygon points="{pts}" fill="#f4f4f4" stroke="#333" stroke-width="{FAC*S}"/>')
# cores
for c in CORES:
    pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in c.exterior.coords)
    parts.append(f'<polygon points="{pts}" fill="#999" stroke="#555" stroke-width="1"/>')
b=full()
faces,wall_u=build_faces(b); asg=assign(b,faces)
col={0:'#cde',1:'#dec',2:'#cde',3:'#dec',4:'#edc',5:'#edc'}
for f,lab in asg:
    if lab and lab[1] is not None:
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in f.exterior.coords)
        parts.append(f'<polygon points="{pts}" fill="{col[lab[1]]}" fill-opacity="0.5" stroke="none"/>')
for path,t in b.walls:
    if t<=0: continue
    pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in path)
    parts.append(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="{t*S}" stroke-linecap="butt"/>')
for (x,y),typ,unit in b.labels:
    parts.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="9" text-anchor="middle" fill="#000">{typ[:3]}{unit if unit is not None else "P"}</text>')
for (x,y),w,kind,dr in b.doors:
    c='#c00' if kind=='entrance' else '#06c'
    parts.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{c}"/>')
parts.append('</svg>')
open('layout.svg','w').write('\n'.join(parts))
print('wrote layout.svg', W, H)
