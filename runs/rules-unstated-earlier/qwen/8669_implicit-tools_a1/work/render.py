import json
d=json.load(open('layout.json'))
outline=[[2.94,14.13],[1.57,13.61],[0.6,16.2],[1.97,16.72],[0.42,20.83],[0.16,20.73],[0.0,21.16],[6.18,23.47],[10.81,25.21],[10.97,24.79],[10.62,24.65],[12.16,20.55],[13.53,21.06],[14.5,18.47],[13.13,17.96],[13.67,16.51],[14.89,13.26],[14.93,13.28],[15.23,12.48],[15.77,11.03],[17.12,11.54],[18.07,9.0],[16.72,8.5],[18.29,4.31],[18.3,4.31],[18.44,3.94],[12.63,1.76],[7.93,0.0],[7.79,0.38],[8.07,0.48],[6.57,4.49],[6.53,4.59],[5.16,4.07],[4.19,6.67],[5.54,7.18],[4.52,9.9]]
core=[[9.35,13.01],[8.94,14.11],[10.4,14.66],[10.51,14.38],[13.65,15.55],[14.54,13.19],[11.4,12.01],[11.53,11.66],[10.09,11.12],[9.64,12.31],[9.53,12.27],[9.53,12.29],[9.26,12.19],[9.01,12.87],[9.2,12.94],[9.2,12.95]]
S=40; W=22*S; H=27*S
def X(x): return x*S
def Y(y): return H-y*S
cols={0:'#f4cccc',1:'#cce5ff',2:'#d9ead3',3:'#fff2cc'}
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
svg.append(f'<rect width="{W}" height="{H}" fill="white"/>')
pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in outline)
svg.append(f'<polygon points="{pts}" fill="#eeeeee" stroke="#333" stroke-width="{d["facade"]*S}"/>')
cp=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in core)
svg.append(f'<polygon points="{cp}" fill="#999" stroke="#555" stroke-width="2"/>')
for w in d['walls']:
    p=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in w['path'])
    t=w['thickness']
    if t==0:
        svg.append(f'<polyline points="{p}" fill="none" stroke="#888" stroke-width="1" stroke-dasharray="4,3"/>')
    else:
        svg.append(f'<polyline points="{p}" fill="none" stroke="#222" stroke-width="{t*S}" stroke-linejoin="miter"/>')
for dr in d['doors']:
    x,y=dr['at']; col='#c00' if dr['kind']=='entrance' else '#06c'
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{dr["width"]*S/2:.1f}" fill="none" stroke="{col}" stroke-width="2"/>')
for lab in d['labels']:
    x,y=lab['at']; u=lab.get('unit')
    fill=cols.get(u,'#ddd')
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{fill}" stroke="#333"/>')
    txt=lab['type'][:4]+(f' u{u}' if u is not None else ' pub')
    svg.append(f'<text x="{X(x)+5:.1f}" y="{Y(y)-4:.1f}" font-size="11" font-family="sans-serif">{txt}</text>')
svg.append('</svg>')
open('floor.svg','w').write('\n'.join(svg))
print('wrote floor.svg')
