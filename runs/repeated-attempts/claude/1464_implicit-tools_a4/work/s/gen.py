import json, math, sys
from rot import d, toL, toG
from shapely.geometry import Polygon, LineString, Point, LinearRing
from shapely.ops import unary_union, polygonize
FAC=0.3
walls=[]; labels=[]; doors=[]
def W(pts,t): walls.append({'path':[list(p) for p in pts],'thickness':t})
def Lb(p,typ,unit=None):
    l={'at':list(p),'type':typ}
    if unit is not None: l['unit']=unit
    labels.append(l)
def Dr(p,w,kind='room'): doors.append({'at':list(p),'width':w,'kind':kind})

# stair / party walls (local)
W([(8.17,-1.2),(8.17,-11.3)],0.32)        # A | stair1
W([(10.89,-1.4),(10.89,-11.1)],0.26)      # stair1 | B1
W([(20.02,-0.15),(20.02,-12.97)],0.26)    # B1|B2 party
W([(29.08,-1.3),(29.08,-11.2)],0.26)      # B2 | stair2
W([(31.76,-1.35),(31.76,-11.2)],0.26)     # stair2 | C1
W([(40.815,-0.15),(40.815,-13.0)],0.26)   # C1|C2 party
W([(49.94,-1.35),(49.94,-11.3)],0.26)     # C2 | stair3
W([(52.68,-1.37),(52.68,-13.1)],0.36)       # stair3 | D

shaftsL=[[toL(p) for p in c['polygon']] for c in d['cores']]
def shaft_center(u0,u1,v0,v1):
    for s in shaftsL:
        P=Polygon(s)
        c=P.centroid
        if u0<c.x<u1 and v0<c.y<v1: return P
    return None

P=json.load(open('params.json')) if len(sys.argv)>1 else {}
units=[ # idx, s, d, far_c, top_out, bot_out, kind
 (0, 8.01,-1, 8.86, 0.0,-13.08,'2.5'),
 (1, 11.02,1, 9.0, -0.02,-13.12,'3.5'),
 (2, 28.95,-1, 8.93, 0.0,-13.12,'3.5'),
 (3, 31.89,1, 8.925, -0.08,-13.16,'3.5'),
 (5, 49.81,-1, 8.995, -0.06,-13.14,'3.5'),
 (4, 52.86,1, 8.85, -0.11,-13.24,'2.5'),
]
for (ui,s,dd,farc,to,bo,kind) in units:
    vt=to-FAC; D=vt-(bo+FAC)
    def g(up,vp): return (round(s+dd*up,3), round(vt-vp,3))
    def w(pts,t): W([g(*p) for p in pts],t)
    nc=-0.13 if ui not in (0,4) else (-0.16 if ui==0 else -0.18)
    Wf=farc-0.13 if ui not in (0,4) else farc-0.15
    ev=pr.get('ev',hb+0.9) if False else None
    pr=P.get(str(ui),{})
    hb=pr.get('hb',3.7); xl=pr.get('xl',4.6); bb=pr.get('bb',7.85); hs=pr.get('hs',4.9)
    top=-0.15; bot=D+0.15
    Dr(g(nc,7.07 if ui==4 else hb+0.9),1.0,'entrance')
    if kind=='3.5':
        # shaft
        sp=shaft_center(min(s,s+dd*6),max(s,s+dd*6),vt-9,vt-5)
        k=abs(sp.centroid.x-s)
        xs=pr.get('xs',7.0); xb=pr.get('xb',4.3)
        w([(nc,hb),(farc,hb)],0.12)
        w([(xb,top),(xb,hb)],0.12)
        w([(2.0,hs),(2.0,bb)],0.12)
        w([(2.0,hs),(xs,hs)],0.12)
        w([(k,hs),(k,bb)],0.25)
        w([(xs,hb),(xs,bb)],0.12)
        w([(nc,bb),(2.0,bb)],0.12)
        w([(2.0,bb),(k,bb)],0)
        w([(xl,bot),(xl,bb),(farc,bb)],0.3)
        Lb(g(1.0,hb/2),'bedroom',ui); Lb(g((xb+Wf)/2,hb/2),'bedroom',ui)
        Lb(g(1.0,(hb+bb)/2),'corridor',ui)
        Lb(g((2+k)/2,(hs+bb)/2),'kitchen',ui)
        Lb(g((k+xs)/2,(hs+bb)/2),'bathroom',ui)
        Lb(g((xs+Wf)/2,(hb+bb)/2),'storeroom',ui)
        Lb(g(xl/2,(bb+D)/2),'living',ui)
        Lb(g((xl+Wf)/2,(bb+D)/2),'balcony',ui)
        Dr(g(1.0,hb),0.9); Dr(g(xb+0.8,hb),0.9)
        Dr(g((k+xs)/2,hs),0.8); Dr(g(xs,(hb+hs)/2),0.8)
        Dr(g(1.0,bb),0.9); Dr(g(xl,(bb+D)/2),0.9)
    else:
        xb=pr.get('xb',4.8); x1=pr.get('x1',4.5); x2=pr.get('x2',6.0)
        w([(nc,hb),(xb,hb)],0.12)
        w([(xb,top),(xb,hb),(farc-0.33,hb)],0.3)
        w([(2.0,hs),(2.0,bb)],0.12)
        w([(2.0,hs),(x2,hs)],0.12)
        w([(x1,hs),(x1,bb)],0.12)
        w([(x2,hb),(x2,bb)],0.12)
        w([(nc,bb),(2.0,bb)],0.12)
        w([(2.0,bb),(x1,bb)],0)
        w([(x1,bb),(xl,bb)],0.12)
        w([(xl,bot),(xl,bb),(farc,bb)],0.3)
        sp=shaft_center(min(s,s+dd*9.5),max(s,s+dd*9.5),vt-8,vt-4)
        ring=LinearRing(sp.exterior.coords).buffer(0.05,join_style=2).exterior
        W([(round(x,3),round(y,3)) for x,y in ring.coords],0.1)
        Lb(g(1.0,hb/2),'bedroom',ui); Lb(g((xb+Wf)/2,hb/2),'balcony',ui)
        Lb(g(1.0,(hb+bb)/2),'corridor',ui)
        Lb(g((2+x1)/2,(hs+bb)/2),'kitchen',ui)
        Lb(g((x1+x2)/2,(hs+bb)/2),'storeroom',ui)
        Lb(g((x2+Wf)/2,(hb+bb)/2+0.6),'bathroom',ui)
        Lb(g(xl/2,(bb+D)/2),'living',ui)
        Lb(g((xl+Wf)/2,(bb+D)/2),'balcony',ui)
        Dr(g(1.0,hb),0.9); Dr(g((x1+x2)/2,hs),0.8); Dr(g(x2,(hb+hs)/2),0.8)
        Dr(g(1.0,bb),0.9); Dr(g(xl,(bb+D)/2),0.9); Dr(g(xb,hb/2),0.9)

def G(p): x,y=toG(p); return [round(x,2),round(y,2)]
out={'facade':FAC,
 'walls':[{'path':[G(p) for p in w_['path']],'thickness':w_['thickness']} for w_ in walls],
 'labels':[dict(l,at=G(l['at'])) for l in labels],
 'doors':[dict(x,at=G(x['at'])) for x in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
