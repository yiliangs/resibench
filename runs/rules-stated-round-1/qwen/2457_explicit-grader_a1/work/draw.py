import math, sys, json
from raster import Canvas
from geom import to_local, to_global, loutline, cores

SC=30
minx,miny,maxx,maxy=loutline.bounds
PAD=1.2
W=int((maxx-minx+2*PAD)*SC); H=int((maxy-miny+2*PAD)*SC)
def tx(p): return ((p[0]-minx+PAD)*SC,(maxy-p[1]+PAD)*SC)

def draw(layout, fname):
    cv=Canvas(W,H)
    cv.fill_poly([tx(p) for p in loutline.exterior.coords],(245,245,245))
    fac=layout.get('facade',0.25)
    inner=loutline.buffer(-fac)
    if not inner.is_empty:
        band=loutline.difference(inner)
        for g in (band.geoms if band.geom_type=='MultiPolygon' else [band]):
            cv.fill_poly([tx(p) for p in g.exterior.coords],(200,200,200))
    col={'staircase':(255,217,179),'elevator':(217,179,255),'shaft':(179,217,255)}
    for c in cores:
        lp=c['local']
        cv.fill_poly([tx(p) for p in lp.exterior.coords],col[c['type']])
        for h in lp.interiors:
            cv.fill_poly([tx(p) for p in h.coords],(255,255,255))
    # grid
    for gx in range(math.floor(minx),math.ceil(maxx)+1):
        cv.line(tx((gx,miny)),tx((gx,maxy)),1,(230,230,230))
    for gy in range(math.floor(miny),math.ceil(maxy)+1):
        cv.line(tx((minx,gy)),tx((maxx,gy)),1,(230,230,230))
    for w in layout.get('walls',[]):
        path=[tx(p) for p in w['path']]; t=max(w['thickness']*SC,1.5)
        for i in range(len(path)-1):
            cv.line(path[i],path[i+1],t,(60,60,60))
    for d in layout.get('doors',[]):
        x,y=tx(d['at'])
        cv.disc(x,y,4,(220,0,0) if d['kind']=='entrance' else (0,160,0))
    for l in layout.get('labels',[]):
        x,y=tx(l['at']); cv.disc(x,y,3,(0,0,220))
    cv.save(fname)

if __name__=='__main__':
    draw({'facade':0.25,'walls':[],'labels':[],'doors':[]},'/home/agent/work/base.png')
    print('ok')
