import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
import build as B

OUT=B.OUT; CORES=B.CORES; CORE_U=B.CORE_U

def ring(poly,t=0.15):
    return {'path':[list(p) for p in poly.exterior.coords],'thickness':t}

def build_layout(P):
    facade=P['facade']; v0=P['v0']; sw=13.44; se=15.30
    walls=[]; labels=[]; doors=[]
    def W(path,t=0.12): walls.append({'path':[list(map(float,p)) for p in path],'thickness':t})
    def L(at,typ,unit=None):
        d={'at':[float(at[0]),float(at[1])],'type':typ}
        if unit is not None: d['unit']=unit
        labels.append(d)
    def D(at,w=0.85,kind='room'): doors.append({'at':[float(at[0]),float(at[1])],'width':w,'kind':kind})

    # demising
    W([[6.90,v0],[21.30,v0]],0.25)
    W([[sw,v0],[sw,1.50]],0.25)
    W([[se,v0],[se,1.50]],0.25)
    W([[21.10,-7.60],[21.10,2.75]],0.25)
    for c in CORES: walls.append(ring(c,0.15))
    L([(sw+se)/2,(v0+1.45)/2],'corridor')
    D([sw,-10.75],1.0,'room')              # staircase door
    D([se,-10.76],0.9,'room')              # elevator door

    # UNIT 0 south strip
    W([[10.8,-20.2],[10.8,v0]])
    W([[15.6,-20.2],[15.6,v0]])
    W([[18.4,-20.2],[18.4,-17.7]])
    W([[15.6,-17.7],[21.30,-17.7]])
    L([8.9,-18.0],'bedroom',0); L([13.2,-18.0],'living',0)
    L([18.4,-16.5],'kitchen',0); L([17.0,-18.9],'bathroom',0); L([19.8,-18.9],'storeroom',0)
    D([14.37,v0],1.0,'entrance'); D([10.8,-18.0]); D([15.6,-16.5]); D([15.6,-18.9]); D([19.8,-17.7])

    # UNIT 1 west : NW two bedrooms + living ; west middle service
    W([[6.90,-1.0],[13.44,-1.0]])          # NW bedrooms / living
    W([[10.0,-6.6],[10.0,-1.0]])           # bedroomA / bedroomB
    W([[6.90,-6.6],[13.44,-6.6]])          # NW / west middle
    W([[10.4,v0],[10.4,-10.0]])            # kitchen/bath west block
    W([[10.4,-12.85],[13.44,-12.85]])      # kitchen north / stair
    W([[8.79,-10.0],[10.4,-10.0]])         # bath north
    W([[6.90,-14.17],[10.4,-14.17]])       # storeroom / bath south
    L([8.4,-3.8],'bedroom',1)              # bedroomA
    L([11.7,-3.8],'bedroom',1)             # bedroomB
    L([8.4,0.2],'living',1)                # living + bay
    L([11.7,-14.0],'kitchen',1)
    L([9.4,-12.0],'bathroom',1)
    L([10.5,-8.0],'corridor',1)
    L([8.4,-14.8],'storeroom',1)
    D([sw,-8.0],1.0,'entrance')
    D([9.5,-6.6]); D([8.4,-1.0]); D([11.7,-1.0]); D([10.0,-3.8]); D([11.7,-12.85]); D([9.4,-10.0]); D([8.4,-14.17])

    # UNIT 2 east : service west col + continuous corridor + east col rooms
    u2=18.1; cw=17.05
    W([[u2,v0],[u2,1.50]])                 # east col west wall
    W([[cw,-9.96],[cw,1.50]])              # corridor west wall (cores bound below)
    W([[se,-12.85],[u2,-12.85]])           # hall south north wall
    W([[se,-9.96],[cw,-9.96]])             # kitchen north
    W([[se,-6.0],[cw,-6.0]])               # kitchen / bath
    W([[se,-3.0],[cw,-3.0]])               # bath / storeroom
    W([[se,-1.0],[cw,-1.0]])               # storeroom / storeroom2
    W([[u2,-7.0],[21.10,-7.0]])            # living / bedroomA
    W([[u2,-2.5],[21.10,-2.5]])            # bedroomA / bedroomB
    L([16.5,-14.0],'corridor',2)           # entrance hall
    L([17.6,-8.0],'corridor',2)            # internal corridor
    L([16.2,-8.0],'kitchen',2)
    L([16.2,-4.5],'bathroom',2)
    L([16.2,-2.0],'storeroom',2)
    L([16.2,0.2],'storeroom',2)
    L([19.6,-11.0],'living',2)
    L([19.6,-4.8],'bedroom',2)
    L([19.6,-0.5],'bedroom',2)
    D([se,-13.5],1.0,'entrance')
    D([17.6,-12.85]); D([cw,-8.0]); D([cw,-4.5]); D([cw,-2.0]); D([cw,0.2])
    D([u2,-11.0]); D([u2,-4.8]); D([u2,-0.5])

    # LOGGIA
    L([24.0,-2.0],'balcony',2)
    D([21.10,-7.3],1.2,'room')
    return facade,walls,labels,doors

P={'facade':0.3,'v0':-15.4}
facade,walls,labels,doors=build_layout(P)
res,unused,cov=B.compute(facade,walls,labels)
print('unused',['%.2f'%a for a in unused],'cov %.4f'%cov)

def svg():
    minx,miny,maxx,maxy=OUT.bounds; sc=26
    Wd=(maxx-minx)*sc+40; Ht=(maxy-miny)*sc+40
    def T(p): return ((p[0]-minx)*sc+20,(maxy-p[1])*sc+20)
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Ht}">']
    def pts(poly): return ' '.join('%.1f,%.1f'%T(p) for p in poly.exterior.coords)
    s.append(f'<polygon points="{pts(OUT)}" fill="#f5f5f0" stroke="#333" stroke-width="2"/>')
    for c in CORES: s.append(f'<polygon points="{pts(c)}" fill="#999"/>')
    for w in walls:
        if w['thickness']<=0: continue
        pp=' '.join('%.1f,%.1f'%T(p) for p in w['path'])
        s.append(f'<polyline points="{pp}" fill="none" stroke="#222" stroke-width="{max(1,w["thickness"]*sc)}"/>')
    for lab,area,idx in res:
        x,y=T(lab['at'])
        s.append(f'<text x="{x}" y="{y}" font-size="9" text-anchor="middle">{lab["type"][:4]}{lab.get("unit","")} {area:.0f}</text>')
    for d in doors:
        x,y=T(d['at']); s.append(f'<circle cx="{x}" cy="{y}" r="2.5" fill="red"/>')
    s.append('</svg>'); open('/home/agent/work/plan.svg','w').write('\n'.join(s))
svg(); print('svg written')
