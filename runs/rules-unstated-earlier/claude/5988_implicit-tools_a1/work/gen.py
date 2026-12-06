import json, sys
from shapely.geometry import LineString, Polygon
from geo import *
from base import outline
P=dict(cSL=-0.3,cNL=2.4,x4=15.0,x0=37.9,Y=-7.4)
P.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {})
cSL,cNL=P['cSL'],P['cNL']
cSR=iR(*jL(cSL))[1]-P.get('dR',0.3); cNR=iR(*jL(cNL))[1]
W=[]; LB=[]; DR=[]
DT=0.25; IT=0.12
def wall(pts,t=IT): W.append({'path':[[round(x,2),round(y,2)] for x,y in pts],'thickness':t})
def lab(p,t,u=None):
    d={'at':[round(p[0],2),round(p[1],2)],'type':t}
    if u is not None: d['unit']=u
    LB.append(d)
def door(p,w=0.85,k='room'): DR.append({'at':[round(p[0],2),round(p[1],2)],'width':w,'kind':k})
# corridor SE wall: from x4 (L) through J to x5 (R)
wall([L(P['x4'],cSL),jL(cSL),jR(cSR),R(41.545,cSR)],DT)
# unit4 / lobby / stair
wall([L(18.3,cSL),L(18.3,2.0),L(19.0,2.0),L(19.0,7.045),L(20.575,7.045),L(20.575,15.2)],DT)
wall([L(23.695,cNL),L(23.695,12.9)],DT)
wall([L(23.695,cNL),jL(cNL),R(36.795,cNR)],DT)
wall([R(36.795,cNR),R(36.795,9.0)],DT)
wall([R(41.545,P['Y']),R(41.545,2.945),R(39.975,2.945),R(39.975,11.2)],DT)
# SE demising
wall([L(P['x4'],-9.2),L(P['x4'],cSL)],DT)
wall([R(P['x0'],-13.6),R(P['x0'],cSR)],DT)
if 'env' in P:
    lab(L(12,5),'corridor',4); lab(L(20,-4),'corridor',3); lab(R(31,-6),'corridor',0); lab(R(38,-6),'corridor',2)
    lab(R(45,-6),'corridor',5); lab(L(26,6),'corridor',1); lab(L(21,1),'corridor')
else:
    exec(open('units.py').read())
# clip walls to facade centreline polygon
clipP=outline.buffer(-0.15,join_style=2)
out=[]
for w in W:
    if w['thickness']==0 and False: out.append(w); continue
    g=LineString(w['path']).intersection(clipP)
    gs=[g] if g.geom_type=='LineString' else list(getattr(g,'geoms',[]))
    for s in gs:
        if s.geom_type!='LineString' or s.length<0.05: continue
        if s.within(outline.difference(outline.buffer(-0.3,join_style=2)).buffer(0.01)): continue
        out.append({'path':[[round(x,2),round(y,2)] for x,y in s.coords],'thickness':w['thickness']})
lay={'facade':0.3,'walls':out,'labels':LB,'doors':DR}
json.dump(lay,open(P.get('out','layout.json'),'w'))
