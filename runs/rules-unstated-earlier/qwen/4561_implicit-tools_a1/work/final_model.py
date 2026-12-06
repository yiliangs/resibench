import json, math, collections
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
top = np.array([38.77,13.65]) - np.array([3.64,22.75])
bot = np.array([35.29,0.02]) - np.array([3.64,8.33])
dvec = (top/np.linalg.norm(top) + bot/np.linalg.norm(bot)); dvec /= np.linalg.norm(dvec)
nvec = np.array([-dvec[1], dvec[0]]); o = np.array([3.64, 8.33])
def to_uv(p):
    q = np.array(p) - o; return (float(q@dvec), float(q@nvec))
def to_xy(p):
    q = o + p[0]*dvec + p[1]*nvec; return [round(float(q[0]),2), round(float(q[1]),2)]
outline_uv = Polygon([to_uv(p) for p in data['outline']])
inner = outline_uv.buffer(-0.3, join_style=2)
cores = unary_union([Polygon([to_uv(p) for p in c['polygon']]) for c in data['cores']])
FAC=0.3
W=[]; LAB=[]; DOOR=[]
def wall(pts,t): W.append((pts,t))
def lab(uv,typ,unit=None):
    d={'at':list(uv),'type':typ}
    if unit is not None: d['unit']=unit
    LAB.append(d)
def door(uv,w,kind): DOOR.append({'at':list(uv),'width':w,'kind':kind})

# ===== envelope walls (jog corridor) =====
wall([(3.66,4.50),(12.16,4.50)],0.12)
wall([(16.91,4.50),(25.39,4.50)],0.12)
wall([(3.66,5.88),(10.86,5.88)],0.12)
wall([(10.86,7.96),(18.21,7.96)],0.12)
wall([(12.16,6.54),(16.91,6.54)],0.12)
wall([(18.21,5.89),(25.39,5.89)],0.12)
wall([(12.16,4.50),(12.16,6.54)],0.20)
wall([(16.91,4.50),(16.91,6.54)],0.20)
wall([(3.66,4.50),(3.66,5.88)],0.20)
wall([(25.39,4.50),(25.39,5.89)],0.20)
wall([(3.56,7.22),(9.20,7.22)],0.20)
wall([(9.20,7.22),(9.20,5.88)],0.20)
wall([(10.86,5.88),(10.86,9.53)],0.20)
wall([(3.56,9.53),(10.86,9.53)],0.20)
wall([(3.56,7.22),(3.56,9.53)],0.20)
wall([(20.01,7.23),(25.49,7.23)],0.20)
wall([(20.01,5.89),(20.01,7.23)],0.20)
wall([(18.21,5.89),(18.21,9.54)],0.20)
wall([(18.21,9.54),(25.49,9.54)],0.20)
wall([(25.49,7.23),(25.49,9.54)],0.20)
wall([(21.85,4.12),(21.85,4.50)],0.20)
wall([(23.70,4.12),(23.70,4.50)],0.20)
wall([(21.85,4.12),(23.70,4.12)],0.20)
wall([(-3.9,5.80),(3.66,5.80)],0.20)
wall([(7.80,4.50),(7.80,-0.2)],0.20)
wall([(7.06,9.53),(7.06,14.2)],0.20)
wall([(21.85,4.50),(21.85,-0.2)],0.20)
wall([(25.39,5.89),(25.39,6.20)],0.20)
wall([(25.39,6.20),(33.2,6.20)],0.20)
wall([(23.00,9.54),(23.00,14.2)],0.20)
T=0.10
# ===== WL unit2 (2.5) =====
wall([(-0.35,0.0),(-0.35,5.7)],T)
wall([(-0.35,3.55),(3.60,3.55)],T)
wall([(3.60,0.0),(3.60,3.55)],T)
wall([(3.76,0.0),(3.76,2.55)],T)
wall([(3.60,2.55),(7.8,2.55)],T)
wall([(5.35,2.55),(5.35,4.5)],T)
lab((-1.9,3.0),'living',2); lab((1.6,1.8),'bedroom',2); lab((5.7,1.4),'kitchen',2)
lab((6.6,3.5),'bathroom',2); lab((4.5,3.5),'corridor',2)
door((4.5,4.50),1.0,'entrance'); door((-0.35,4.6),0.85,'room'); door((1.6,3.55),0.85,'room')
door((4.5,2.55),0.85,'room'); door((5.35,3.5),0.8,'room')
# ===== WU unit1 (3.5) =====
wall([(0.55,5.8),(0.55,14.2)],T)
wall([(-3.9,8.75),(3.56,8.75)],T)
wall([(1.45,8.75),(1.45,14.2)],T)
wall([(1.45,11.15),(3.56,11.15)],T)
wall([(3.61,9.53),(3.61,14.2)],T)
lab((-1.9,11.0),'living',1); lab((-1.9,7.3),'bedroom',1); lab((5.3,11.8),'bedroom',1)
lab((2.6,12.4),'kitchen',1); lab((2.6,9.9),'bathroom',1); lab((2.0,7.2),'corridor',1)
door((9.20,6.5),1.0,'entrance'); door((0.55,7.3),0.85,'room'); door((0.55,10.5),0.85,'room')
door((1.45,9.9),0.8,'room'); door((1.45,12.3),0.85,'room'); door((3.61,12.3),0.85,'room')
door((1.0,8.75),0.85,'room')
# ===== ML unit0 (3.5) =====
wall([(10.81,0.0),(10.81,4.5)],0.2)
wall([(12.16,0.0),(12.16,6.54)],0.2)
wall([(10.81,1.55),(12.16,1.55)],T)
wall([(12.16,4.45),(16.91,4.45)],0.0)
wall([(16.91,0.0),(16.91,6.54)],0.2)
wall([(18.26,0.0),(18.26,4.5)],0.2)
lab((14.5,2.3),'living',0); lab((14.5,5.5),'kitchen',0); lab((9.3,2.3),'bedroom',0)
lab((20.0,2.0),'bedroom',0); lab((11.4,3.0),'bathroom',0)
lab((11.4,0.9),'corridor',0); lab((17.6,2.3),'corridor',0)
door((14.5,6.54),1.0,'entrance'); door((10.81,0.9),0.85,'room'); door((11.4,1.55),0.8,'room')
door((12.16,0.9),0.85,'room'); door((14.5,4.45),0.9,'room'); door((16.91,2.3),0.85,'room')
door((18.26,2.0),0.85,'room')
# ===== MU unit3 (3.5) =====
wall([(10.81,9.53),(10.81,14.2)],0.2)
wall([(12.16,7.96),(12.16,14.2)],0.2)
wall([(10.81,10.55),(12.16,10.55)],T)
wall([(12.16,10.05),(16.91,10.05)],0.0)
wall([(16.91,7.96),(16.91,14.2)],0.2)
wall([(18.26,9.54),(18.26,14.2)],0.2)
wall([(21.25,9.54),(21.25,14.2)],0.2)
lab((14.5,12.0),'living',3); lab((14.5,9.0),'kitchen',3); lab((8.9,11.8),'bedroom',3)
lab((19.7,11.8),'bedroom',3); lab((11.4,9.2),'bathroom',3); lab((22.1,11.8),'storeroom',3)
lab((11.4,12.2),'corridor',3); lab((17.6,11.0),'corridor',3)
door((14.5,7.96),1.0,'entrance'); door((10.81,12.0),0.85,'room'); door((11.4,10.55),0.8,'room')
door((12.16,12.2),0.85,'room'); door((14.5,10.05),0.9,'room'); door((16.91,11.0),0.85,'room')
door((18.26,12.0),0.85,'room'); door((21.25,12.0),0.8,'room')
# ===== EL unit4 (2.5) =====
wall([(21.85,2.55),(25.44,2.55)],T)
wall([(25.44,0.0),(25.44,3.85)],T)
wall([(25.44,3.85),(28.45,3.85)],T)
wall([(28.45,0.0),(28.45,6.2)],T)
wall([(28.45,4.45),(30.55,4.45)],T)
wall([(30.55,4.45),(30.55,6.2)],T)
lab((31.0,3.0),'living',4); lab((26.9,2.0),'bedroom',4); lab((23.6,1.4),'kitchen',4)
lab((29.5,5.3),'bathroom',4); lab((26.9,5.0),'corridor',4)
door((25.39,5.0),1.0,'entrance'); door((23.6,2.55),0.85,'room'); door((26.9,3.85),0.85,'room')
door((28.45,4.1),0.85,'room'); door((28.45,5.3),0.8,'room')
# ===== EU unit5 (3.5) =====
wall([(25.44,6.2),(25.44,14.2)],T)
wall([(28.45,6.2),(28.45,14.2)],T)
wall([(25.44,8.55),(28.45,8.55)],T)
wall([(25.44,10.15),(28.45,10.15)],T)
wall([(28.45,10.45),(33.2,10.45)],T)
wall([(23.0,11.55),(25.44,11.55)],T)
lab((30.6,8.3),'living',5); lab((30.6,12.0),'bedroom',5); lab((26.9,12.0),'bedroom',5)
lab((26.9,7.3),'kitchen',5); lab((26.9,9.3),'bathroom',5)
lab((24.2,12.6),'dining',5); lab((24.2,10.5),'storeroom',5); lab((22.7,6.5),'corridor',5)
door((20.01,6.5),1.0,'entrance'); door((25.44,6.7),0.85,'room'); door((26.9,8.55),0.8,'room')
door((26.9,10.15),0.85,'room'); door((28.45,10.3),0.85,'room'); door((30.5,10.45),0.85,'room')
door((25.44,12.5),0.85,'room'); door((24.2,11.55),0.8,'room')
# ===== corridor =====
lab((14.5,7.2),'corridor')
door((10.0,5.88),1.1,'room'); door((19.1,5.89),1.1,'room')

def emit():
    return {'facade':FAC,
            'walls':[{'path':[to_xy(p) for p in pts],'thickness':t} for pts,t in W],
            'labels':[{'at':to_xy(l['at']),'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in LAB],
            'doors':[{'at':to_xy(dd['at']),'width':dd['width'],'kind':dd['kind']} for dd in DOOR]}

def wp(pts,t): return LineString(pts).buffer(max(t,0.004)/2, cap_style=2, join_style=2)
def verify():
    walls_u = unary_union([wp(p,t) for p,t in W])
    free = inner.difference(cores).difference(walls_u)
    comps = [c for c in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if c.area>0.02]
    assign=[]
    for l in LAB:
        pt=Point(l['at']); hit=None
        for i,c in enumerate(comps):
            if c.covers(pt): hit=i; break
        assign.append((l,hit))
    unlabeled=[i for i,c in enumerate(comps) if not any(h==i for _,h in assign)]
    print('comps',len(comps),'unlabeled',[(round(comps[i].area,2),tuple(round(v,1) for v in comps[i].bounds)) for i in unlabeled])
    nets={}; bycomp=collections.defaultdict(list)
    for l,h in assign:
        if h is None: print('LABEL HOMELESS',l); continue
        bycomp[h].append((l['type'],l.get('unit')))
        if 'unit' in l: nets[l['unit']]=nets.get(l['unit'],0)+comps[h].area
    print('NETS', {k:round(v,2) for k,v in sorted(nets.items())}, 'targets {0:63,1:70,2:53,3:70,4:53,5:63}')
    for h,labs in bycomp.items():
        if len(labs)>1: print('MERGED A%.1f'%comps[h].area,tuple(round(v,1) for v in comps[h].bounds),labs)
    # connectivity (doors cut openings): rebuild free with door gaps
    doorcuts=[]
    for dd in DOOR:
        pt=Point(dd['at']); w=dd['width']
        # find wall direction near door: cut a small square opening
        doorcuts.append(pt.buffer(w/2, cap_style=3))
    free2 = free
    for dc in doorcuts: free2 = free2.union(dc.intersection(walls_u))
    comps2=[c for c in (free2.geoms if free2.geom_type=='MultiPolygon' else [free2]) if c.area>0.02]
    # map original comps to comps2 via representative point
    def comp2_of(pt):
        for i,c in enumerate(comps2):
            if c.covers(pt): return i
        return None
    adj=collections.defaultdict(set); comp_unit={}
    for l,h in assign:
        if h is not None: comp_unit[h]=l.get('unit','CORR')
    c2unit={}
    for h,c in enumerate(comps):
        u=comp_unit.get(h)
        k=comp2_of(c.representative_point())
        if k is not None: c2unit[k]=u
    for dd in DOOR:
        pt=Point(dd['at']); near=[i for i,c in enumerate(comps2) if c.distance(pt)<0.05]
        for a in near:
            for b in near:
                if a!=b: adj[a].add(b); adj[b].add(a)
    ent2=set()
    for dd in DOOR:
        if dd['kind']=='entrance':
            pt=Point(dd['at'])
            for i,c in enumerate(comps2):
                if c.distance(pt)<0.05: ent2.add(i)
    for u in range(6):
        rooms2=[k for k,cu in c2unit.items() if cu==u]
        start=[k for k in rooms2 if k in ent2]
        seen=set(start); stack=list(start)
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y not in seen and c2unit.get(y)==u: seen.add(y); stack.append(y)
        miss=[k for k in rooms2 if k not in seen]
        if miss: print('UNIT',u,'DISCONNECTED',[(round(comps2[k].area,1)) for k in miss])
    bad=[]
    for i in range(len(comps)):
        for j in range(i+1,len(comps)):
            ui=comp_unit.get(i); uj=comp_unit.get(j)
            if ui is not None and uj is not None and ui!=uj and comps[i].distance(comps[j])<0.02:
                bad.append((ui,uj))
    print('DEMISING touches',bad[:20])

if __name__=='__main__':
    verify()
    json.dump(emit(),open('/home/agent/work/layout.json','w'),indent=1)
    print('emitted walls',len(W),'labels',len(LAB),'doors',len(DOOR))
