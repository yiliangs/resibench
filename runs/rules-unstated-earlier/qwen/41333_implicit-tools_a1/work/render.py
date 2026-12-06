import json
from shapely.geometry import Polygon, LineString
inp = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
lay = json.load(open('/home/agent/work/layout.json'))
S=28; W,H=21*S,23*S
def X(x): return x*S+10
def Y(y): return H-(y*S+10)
def pts(coords): return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in coords)
out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:#fff">']
out.append(f'<polygon points="{pts(inp["outline"])}" fill="#f4f4f4" stroke="#333" stroke-width="1"/>')
fi=Polygon(inp['outline']).buffer(-lay['facade'],join_style=2)
out.append(f'<polygon points="{pts(fi.exterior.coords)}" fill="#fff" stroke="none"/>')
for core in inp['cores']:
    p=core['polygon']; ext=p['exterior'] if isinstance(p,dict) else p
    out.append(f'<polygon points="{pts(ext)}" fill="#bbb" stroke="#666"/>')
for w in lay['walls']:
    if w['thickness']>0:
        r=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
        out.append(f'<polygon points="{pts(r.exterior.coords)}" fill="#222"/>')
    else:
        out.append(f'<polyline points="{pts(w["path"])}" fill="none" stroke="#e67e22" stroke-width="1.5" stroke-dasharray="4,3"/>')
cols={'living':'#d5e8d4','kitchen':'#fff2cc','bedroom':'#dae8fc','bathroom':'#e1d5e7','corridor':'#f8cecc'}
for lab in lay['labels']:
    x,y=lab['at']; u=lab.get('unit','-')
    out.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="4" fill="{cols[lab["type"]]}" stroke="#333"/>')
    out.append(f'<text x="{X(x)+6}" y="{Y(y)+4}" font-size="11" font-family="sans-serif">{lab["type"][:4]} u{u}</text>')
for d in lay['doors']:
    x,y=d['at']
    out.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{d["width"]*S/2:.1f}" fill="none" stroke="#c00" stroke-width="2"/>')
out.append('</svg>')
open('/home/agent/work/preview.svg','w').write('\n'.join(out))
print('ok')
