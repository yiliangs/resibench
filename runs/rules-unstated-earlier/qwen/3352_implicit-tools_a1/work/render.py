import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import geom

TYPE_COLOR={'living':'#cfe8cf','kitchen':'#ffe9b3','dining':'#e8f4c8','bedroom':'#cfe0f4',
 'bathroom':'#d8cfe8','corridor':'#f0f0f0','storeroom':'#e8e0d0','balcony':'#f4e0e0'}

def render(layout, path, W=1000):
    outline=geom.outline
    minx,miny,maxx,maxy=outline.bounds
    pad=0.6; minx-=pad;miny-=pad;maxx+=pad;maxy+=pad
    scale=W/(maxx-minx); H=int((maxy-miny)*scale)
    def tx(x):return (x-minx)*scale
    def ty(y):return H-(y-miny)*scale
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="white"/>']
    def poly(p,fill,stroke,op=1.0,sw=1):
        ext=' '.join(f'{tx(x):.1f},{ty(y):.1f}' for x,y in p.exterior.coords)
        out.append(f'<polygon points="{ext}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
        for h in p.interiors:
            hs=' '.join(f'{tx(x):.1f},{ty(y):.1f}' for x,y in h.coords)
            out.append(f'<polygon points="{hs}" fill="white" stroke="{stroke}" stroke-width="{sw}"/>')
    poly(outline,'#fafafa','#222',1.0,2)
    fb=geom.facade_band(layout['facade'])
    for p in (fb.geoms if fb.geom_type=='MultiPolygon' else [fb]):
        poly(p,'#bbb','#888',1.0,0.5)
    # spaces
    sp=geom.spaces(layout['walls'],layout['facade'])
    lab=layout['labels']
    for p in sp:
        # find label inside
        typ=None;unit=None
        for l in lab:
            if p.contains(Point(l['at'])):
                typ=l['type'];unit=l.get('unit');break
        fill=TYPE_COLOR.get(typ,'#fff') if typ else '#fff'
        poly(p,fill,'#444',1.0,0.8)
    for c in geom.cores:
        poly(c,'#e0607a','#700',1.0,1)
    # walls
    for w in layout['walls']:
        ls=LineString(w['path'])
        pts=' '.join(f'{tx(x):.1f},{ty(y):.1f}' for x,y in w['path'])
        sw=max(1,w['thickness']*scale)
        out.append(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="{sw:.1f}" stroke-linecap="butt"/>')
    # grid
    for gx in range(math.ceil(minx),math.floor(maxx)+1):
        if gx%2==0:
            out.append(f'<line x1="{tx(gx):.1f}" y1="0" x2="{tx(gx):.1f}" y2="{H}" stroke="#99c" stroke-width="0.4" opacity="0.5"/>')
            out.append(f'<text x="{tx(gx)+2:.1f}" y="12" font-size="11" fill="#44a">{gx}</text>')
    for gy in range(math.ceil(miny),math.floor(maxy)+1):
        if gy%2==0:
            out.append(f'<line x1="0" y1="{ty(gy):.1f}" x2="{W}" y2="{ty(gy):.1f}" stroke="#99c" stroke-width="0.4" opacity="0.5"/>')
            out.append(f'<text x="2" y="{ty(gy)-2:.1f}" font-size="11" fill="#44a">{gy}</text>')
    # labels
    for l in lab:
        x,y=l['at'];t=l['type'];u=l.get('unit','')
        out.append(f'<circle cx="{tx(x):.1f}" cy="{ty(y):.1f}" r="2.5" fill="#000"/>')
        out.append(f'<text x="{tx(x)+4:.1f}" y="{ty(y)-4:.1f}" font-size="12" fill="#000">{t}{(" u"+str(u)) if u!="" else ""}</text>')
    for d in layout['doors']:
        x,y=d['at']
        out.append(f'<circle cx="{tx(x):.1f}" cy="{ty(y):.1f}" r="4" fill="none" stroke="#06c" stroke-width="2"/>')
    out.append('</svg>')
    open(path,'w').write('\n'.join(out))

if __name__=='__main__':
    layout=json.loads(open(sys.argv[1]).read())
    render(layout, sys.argv[2] if len(sys.argv)>2 else '/home/agent/work/layout.svg')
    print('rendered')
