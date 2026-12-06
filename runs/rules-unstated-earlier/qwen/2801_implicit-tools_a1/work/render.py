import json
from geom import OUT, DATA
L = json.load(open('/home/agent/work/layout.json'))
S = 14
W = int(22*S); H = int(47*S)
def X(x): return x*S
def Y(y): return H - y*S
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="white"/>']
pts = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in OUT.exterior.coords)
parts.append(f'<polygon points="{pts}" fill="#f7f7f7" stroke="#333" stroke-width="1"/>')
for c in DATA['cores']:
    p = c['polygon']
    ext = p['exterior'] if isinstance(p, dict) else p
    col = '#bbb' if c['type'] == 'staircase' else '#999'
    pp = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in ext)
    parts.append(f'<polygon points="{pp}" fill="{col}" stroke="#555" stroke-width="0.5"/>')
ucol = {0: '#e8f0fe', 1: '#e6f4ea', 2: '#fef7e0', 3: '#fce8e6'}
for lb in L['labels']:
    pass
for w in L['walls']:
    th = w['thickness']
    pp = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in w['path'])
    if th > 0:
        parts.append(f'<polyline points="{pp}" fill="none" stroke="#222" stroke-width="{th*S:.1f}" stroke-linecap="butt"/>')
    else:
        parts.append(f'<polyline points="{pp}" fill="none" stroke="#4a90d9" stroke-width="1" stroke-dasharray="3,2"/>')
for d in L['doors']:
    x, y = d['at']
    col = '#d00' if d['kind'] == 'entrance' else '#0a0'
    parts.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{d["width"]*S/2:.1f}" fill="none" stroke="{col}" stroke-width="1.5"/>')
for lb in L['labels']:
    x, y = lb['at']
    u = lb.get('unit', 'P')
    parts.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="6" text-anchor="middle" fill="#333">{lb["type"][:4]}{u}</text>')
parts.append('</svg>')
open('/home/agent/work/plan.svg', 'w').write('\n'.join(parts))
print('wrote plan.svg')
