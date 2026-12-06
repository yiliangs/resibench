import json
from build_full import full
from frame import to_world, outline_f, cores_f, DATA
from check import facade_band
from shapely.geometry import Polygon

def r2(p):
    w = to_world(p)
    return [round(w[0],2), round(w[1],2)]

def main():
    W,L,D = full()
    out = {"facade":0.3,
           "walls":[{"path":[r2(p) for p in path],"thickness":t} for path,t in W],
           "labels":[{"at":r2(l['at']),**({k:v for k,v in l.items() if k!='at'})} for l in L],
           "doors":[{"at":r2(d['at']),**({k:v for k,v in d.items() if k!='at'})} for d in D]}
    json.dump(out, open('layout.json','w'), separators=(',',':'))
    print('wrote layout.json', len(out['walls']),'walls',len(out['labels']),'labels',len(out['doors']),'doors')
    # SVG in frame coords
    S=14; H=28*14
    def X(u): return u*S
    def Y(v): return H - v*S
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{53*S}" height="{H}">']
    svg.append(f'<rect width="100%" height="100%" fill="white"/>')
    def poly(g,fill,stroke='none',sw=0):
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in g.exterior.coords)
        svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    poly(outline_f,'#f4f4f4','black',1)
    fb=facade_band()
    for g in (fb.geoms if fb.geom_type=='MultiPolygon' else [fb]):
        poly(g,'#cccccc')
    for c in cores_f:
        poly(c,'#999999')
    for path,t in W:
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in path)
        col='#000000' if t>0 else '#00aa00'
        svg.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{max(t*S,1):.1f}"/>')
    for d in D:
        u,v=d['at']; col='red' if d['kind']=='entrance' else 'blue'
        svg.append(f'<circle cx="{X(u):.1f}" cy="{Y(v):.1f}" r="3" fill="{col}"/>')
    for l in L:
        u,v=l['at']; t=l['type'][:3]+str(l.get('unit',''))
        svg.append(f'<text x="{X(u):.1f}" y="{Y(v):.1f}" font-size="9" text-anchor="middle" fill="#333">{t}</text>')
    svg.append('</svg>')
    open('layout.svg','w').write('\n'.join(svg))
    print('wrote layout.svg')

if __name__=='__main__':
    main()
