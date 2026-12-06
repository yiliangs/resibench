import json, math, sys
from shapely.geometry import Polygon
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
def core_poly(c):
    p=c['polygon']
    return Polygon(p['exterior'], p.get('holes',[])) if isinstance(p,dict) else Polygon(p)

def svg(polys, fname, W=900, H=1000, rot=0.0, extra=None):
    # polys: list of (shapely geom, fill, stroke)
    allp = unary = None
    from shapely.ops import unary_union
    u = unary_union([p for p,_,_ in polys])
    minx,miny,maxx,maxy = u.bounds
    pad=1.0
    minx-=pad;miny-=pad;maxx+=pad;maxy+=pad
    sx = W/(maxx-minx); sy=H/(maxy-miny); s=min(sx,sy)
    def tx(x,y):
        return ((x-minx)*s, H-(y-miny)*s)
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">'%(W,H)]
    parts.append('<rect width="100%%" height="100%%" fill="white"/>')
    for g,fill,stroke in polys:
        if g.geom_type=='Polygon': gs=[g]
        else: gs=list(g.geoms)
        for p in gs:
            ext=' '.join('%.2f,%.2f'%tx(x,y) for x,y in p.exterior.coords)
            parts.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="1"/>'%(ext,fill,stroke))
            for h in p.interiors:
                hh=' '.join('%.2f,%.2f'%tx(x,y) for x,y in h.coords)
                parts.append('<polygon points="%s" fill="white" stroke="%s" stroke-width="1"/>'%(hh,stroke))
    if extra: parts.append(extra(tx,s))
    parts.append('</svg>')
    open(fname,'w').write('\n'.join(parts))

if __name__=='__main__':
    rot = float(sys.argv[1]) if len(sys.argv)>1 else 0.0
    out = affinity.rotate(Polygon(D['outline']), -rot, origin=(0,0))
    polys=[(out,'#eeeeee','#333333')]
    cols={'staircase':'#f4a','#elevator':'#aaf','shaft':'#afa'}
    for c in D['cores']:
        p=affinity.rotate(core_poly(c),-rot,origin=(0,0))
        polys.append((p, '#ffcc88' if c['type']=='staircase' else '#88aaff', '#000'))
    def grid(tx,s):
        g=[]
        import math
        lo=-10;hi=50
        for v in range(lo,hi,5):
            x1,y1=tx(v,lo);x2,y2=tx(v,hi)
            g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ddd" stroke-width="0.5"/>'%(x1,y1,x2,y2))
            g.append('<text x="%.1f" y="%.1f" font-size="9" fill="#999">%d</text>'%(x1+1,y1-2,v))
            x1,y1=tx(lo,v);x2,y2=tx(hi,v)
            g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ddd" stroke-width="0.5"/>'%(x1,y1,x2,y2))
            g.append('<text x="%.1f" y="%.1f" font-size="9" fill="#999">%d</text>'%(x1+1,y1-2,v))
        return '\n'.join(g)
    svg(polys, '/home/agent/work/plate_%d.svg'%int(rot), rot=rot, extra=grid)
    print('wrote plate_%d.svg'%int(rot))
