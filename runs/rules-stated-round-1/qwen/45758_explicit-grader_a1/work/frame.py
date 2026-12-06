import json, math
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
E1 = (0.9450281213238729, -0.3269890669534249)   # long axis, ~ -19.09 deg
E2 = (0.3269890669534249, 0.9450281213238729)    # ~ +70.91 deg

def to_local(p):
    return (p[0]*E1[0]+p[1]*E1[1], p[0]*E2[0]+p[1]*E2[1])

def to_global(p):
    return (p[0]*E1[0]+p[1]*E2[0], p[0]*E1[1]+p[1]*E2[1])

OUT = [to_local(p) for p in data['outline']]
CORES = [(c['type'], [to_local(p) for p in c['polygon']]) for c in data['cores']]

def svg(path, walls=None, labels=None, doors=None, fname='/home/agent/work/plan.svg'):
    # walls/labels/doors in LOCAL coords
    S = 28
    xs = [p[0] for p in OUT]; ys = [p[1] for p in OUT]
    x0, x1 = min(xs)-1, max(xs)+1
    y0, y1 = min(ys)-1, max(ys)+1
    W = (x1-x0)*S; H = (y1-y0)*S
    def T(p):
        return ((p[0]-x0)*S, H-(p[1]-y0)*S)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">']
    out.append(f'<rect width="{W}" height="{H}" fill="white"/>')
    # grid
    gx = math.floor(x0)
    while gx <= x1:
        a=T((gx,y0)); b=T((gx,y1))
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#eee" stroke-width="1"/>')
        out.append(f'<text x="{a[0]+2:.1f}" y="{H-4:.1f}" font-size="10" fill="#999">{gx}</text>')
        gx+=1
    gy = math.floor(y0)
    while gy <= y1:
        a=T((x0,gy)); b=T((x1,gy))
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#eee" stroke-width="1"/>')
        out.append(f'<text x="2" y="{a[1]-2:.1f}" font-size="10" fill="#999">{gy}</text>')
        gy+=1
    pts = ' '.join(f'{T(p)[0]:.1f},{T(p)[1]:.1f}' for p in OUT)
    out.append(f'<polygon points="{pts}" fill="#f7f7f7" stroke="black" stroke-width="3"/>')
    for typ, poly in CORES:
        pts = ' '.join(f'{T(p)[0]:.1f},{T(p)[1]:.1f}' for p in poly)
        col = {'staircase':'#cfc','elevator':'#ccf','shaft':'#fcc'}[typ]
        out.append(f'<polygon points="{pts}" fill="{col}" stroke="green" stroke-width="2"/>')
        c = Polygon(poly).centroid
        t=T((c.x,c.y))
        out.append(f'<text x="{t[0]:.0f}" y="{t[1]:.0f}" font-size="11" fill="green" text-anchor="middle">{typ}</text>')
    if walls:
        for w in walls:
            th = w.get('thickness',0.15)
            pts = ' '.join(f'{T(p)[0]:.1f},{T(p)[1]:.1f}' for p in w['path'])
            sw = max(th*S, 1)
            col = '#444' if th>0 else '#f80'
            out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="butt"/>')
    if doors:
        for d in doors:
            t=T(d['at'])
            out.append(f'<circle cx="{t[0]:.1f}" cy="{t[1]:.1f}" r="4" fill="red"/>')
    if labels:
        for l in labels:
            t=T(l['at'])
            txt = l['type'] + (f" u{l['unit']}" if 'unit' in l else '')
            out.append(f'<text x="{t[0]:.0f}" y="{t[1]:.0f}" font-size="11" fill="blue" text-anchor="middle">{txt}</text>')
    out.append('</svg>')
    open(fname,'w').write('\n'.join(out))

if __name__ == '__main__':
    svg(None)
    print('outline local:')
    for p in OUT: print(round(p[0],2), round(p[1],2))
    for t,poly in CORES:
        print(t, [(round(x,2),round(y,2)) for x,y in poly])
