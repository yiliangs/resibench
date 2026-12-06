import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])

def corepoly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [corepoly(c) for c in D['cores']]

def render(path, layout=None, grid=2):
    minx, miny, maxx, maxy = OUT.bounds
    s = 22
    W = (maxx-minx)*s+40; H=(maxy-miny)*s+40
    def T(p):
        return (20+(p[0]-minx)*s, H-20-(p[1]-miny)*s)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}"><rect width="100%" height="100%" fill="white"/>']
    # grid
    x = math.ceil(minx/grid)*grid
    while x < maxx:
        a=T((x,miny)); b=T((x,maxy))
        parts.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#ddd" stroke-width="0.5"/>')
        parts.append(f'<text x="{a[0]:.1f}" y="{a[1]+12:.1f}" font-size="9" fill="#888">{x}</text>')
        x+=grid
    y = math.ceil(miny/grid)*grid
    while y < maxy:
        a=T((minx,y)); b=T((maxx,y))
        parts.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#ddd" stroke-width="0.5"/>')
        parts.append(f'<text x="{a[0]-16:.1f}" y="{a[1]:.1f}" font-size="9" fill="#888">{y}</text>')
        y+=grid
    def poly_svg(p, fill, stroke='black', sw=1, op=1.0):
        rings = [p.exterior]+list(p.interiors) if isinstance(p,Polygon) else [g.exterior for g in p.geoms]
        d=''
        for r in rings:
            pts=[T(c) for c in r.coords]
            d+='M '+' L '.join(f'{a:.1f},{b:.1f}' for a,b in pts)+' Z '
        parts.append(f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}" fill-rule="evenodd"/>')
    poly_svg(OUT,'#f7f7f7')
    if layout:
        fac = layout['facade']
        band = OUT.difference(OUT.buffer(-fac))
        poly_svg(band,'#999','none',0)
        for w in layout['walls']:
            if w['thickness']>0:
                b = LineString(w['path']).buffer(w['thickness']/2, cap_style=2)
                poly_svg(b,'#333','none',0)
        for i,c in enumerate(CORES):
            poly_svg(c,'#c9d8f0')
        for d in layout.get('doors',[]):
            a=T(d['at'])
            parts.append(f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{d["width"]*s/2:.1f}" fill="none" stroke="{"red" if d["kind"]=="entrance" else "orange"}" stroke-width="2"/>')
        cols={'living':'#ffe9a8','kitchen':'#ffd0a8','dining':'#fff2c8','bedroom':'#c8e6c9','bathroom':'#b3e5fc','corridor':'#eeeeee','storeroom':'#d7ccc8','balcony':'#e1bee7'}
        for l in layout['labels']:
            a=T(l['at'])
            t=l['type']
            parts.append(f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="3" fill="{cols.get(t,"#fff")}" stroke="black"/>')
            parts.append(f'<text x="{a[0]+4:.1f}" y="{a[1]-4:.1f}" font-size="10" fill="#000">{t[:4]}{l.get("unit","")}</text>')
    else:
        for c in CORES: poly_svg(c,'#c9d8f0')
    parts.append('</svg>')
    open(path,'w').write(''.join(parts))

def analyse(layout, verbose=True):
    fac=layout['facade']
    inner = OUT.buffer(-fac)
    wallgeoms=[LineString(w['path']).buffer(w['thickness']/2, cap_style=2) for w in layout['walls'] if w['thickness']>0]
    solid = unary_union(wallgeoms+CORES)
    free = inner.difference(solid)
    polys = list(free.geoms) if hasattr(free,'geoms') else [free]
    res=[]
    for l in layout['labels']:
        pt=Point(l['at'])
        hit=[p for p in polys if p.contains(pt)]
        if not hit:
            res.append((l,None,0.0)); continue
        p=hit[0]
        res.append((l,p,p.area))
    if verbose:
        tot={}
        for l,p,a in res:
            u=l.get('unit')
            print(f"{l['type']:10s} u={u} area={a:7.2f} at={l['at']}" + ('' if p is not None else '  <<< NO REGION'))
            if u is not None: tot[u]=tot.get(u,0)+a
        print('unit totals:', {k:round(v,2) for k,v in sorted(tot.items())})
        print('targets   :', {p['unit_index']:p['net_area'] for p in D['programme']})
        labelled=unary_union([p for l,p,a in res if p is not None])
        unused=free.difference(labelled)
        print('free area', round(free.area,2), 'unused', round(unused.area,2))
    return res

if __name__=='__main__':
    render('/home/agent/work/plate.svg')
    print('outline area', OUT.area, 'bounds', OUT.bounds)
    for c,p in zip(D['cores'],CORES):
        print(c['type'], round(p.area,2), p.bounds)
