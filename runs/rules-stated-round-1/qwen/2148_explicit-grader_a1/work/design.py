import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import geom
from geom import rot, unrot, OUTLINE, CORES, CORE_UNION, PROG

FAC = 0.3
walls, labels, doors = [], [], []
def W(path, t=0.12): walls.append({'path': path, 'thickness': t})
def L(at, typ, unit=None):
    d={'at':at,'type':typ}
    if unit is not None: d['unit']=unit
    labels.append(d)
def D(at, width=0.85, kind='room'): doors.append({'at':at,'width':width,'kind':kind})

Y0,Y1 = 13.0,32.5
xB1=-11.973; xA1=-9.257; xB2=3.342; xA2=6.082; xM=-3.05
yF=22.6; ySA=25.183; ySB=25.148
yH0=22.5; yH1=24.5

W([[xB1,yF],[xB1,Y1]],0.2)
W([[xA1,Y0],[xA1,Y1]],0.2)
W([[xB2,Y0],[xB2,Y1]],0.2)
W([[xA2,yF],[xA2,Y1]],0.2)
W([[xM,Y0],[xM,Y1]],0.2)
W([[xB1,yF],[xA1,yF]],0.2)
W([[xB2,yF],[xA2,yF]],0.2)
W([[xB1,ySA],[xA1,ySA]],0.2)
W([[xB2,ySB],[xA2,ySB]],0.2)
for t,g in CORES:
    if t=='shaft':
        a,b,c,d=g.bounds; e=0.06
        W([[a-e,b-e],[c+e,b-e],[c+e,d+e],[a-e,d+e],[a-e,b-e]],0.1)

def sbay(x0,x1,unit,door_x):
    W([[x0-0.3,15.8],[x1+0.3,15.8]],0.2)
    L([(x0+x1)/2,15.2],'balcony',unit)
    D([door_x,15.8],0.85,'room')
sbay(-16.98,-13.57,1,-16.6)
sbay(-8.05,-4.61,0,-7.7)
sbay(-1.43,2.0,3,1.5)
sbay(7.54,10.96,2,8.0)

def band(xw,xe):
    W([[xw-0.4,yH1],[xe+0.4,yH1]],0.12)
    W([[xw-0.4,yH0],[xe+0.4,yH0]],0.12)

# ---------- UNIT 0 (mid-west, 3.5rm, 81) ----------
u=0; xw=-9.157; xe=-3.15; xv=-6.0
W([[xv,yH1],[xv,Y1]],0.12)
band(xw,xe)
W([[-6.3,15.8],[-6.3,yH0]],0.12)
W([[-4.7,15.8],[-4.7,yH0]],0.12)
W([[-4.7,19.5],[xe+0.4,19.5]],0.12)
L([-7.5,27.5],'living',u)
L([-4.5,27.5],'bedroom',u)
L([-6.0,23.5],'corridor',u)
L([-7.7,19.5],'bedroom',u)
L([-5.5,19.5],'bathroom',u)
L([-3.9,20.8],'kitchen',u)
L([-3.9,17.8],'storeroom',u)
D([xA1,27.5],1.0,'entrance')
D([-7.5,yH1],0.85)
D([xv,27.5],0.85)
D([-7.7,yH0],0.85)
D([-5.5,yH0],0.85)
D([-3.9,yH0],0.85)
D([-3.9,19.5],0.85)

# ---------- UNIT 3 (mid-east, 3.5rm, 83) ----------
u=3; xw=-2.95; xe=3.242; xv=0.2
W([[xv,yH1],[xv,Y1]],0.12)
band(xw,xe)
W([[0.5,15.8],[0.5,yH0]],0.12)
W([[-1.0,15.8],[-1.0,yH0]],0.12)
W([[xw,19.5],[-1.0,19.5]],0.12)
L([1.7,27.5],'living',u)
L([-1.3,27.5],'bedroom',u)
L([1.7,23.5],'corridor',u)
L([1.9,19.5],'bedroom',u)
L([-0.25,19.5],'bathroom',u)
L([-2.0,20.8],'kitchen',u)
L([-2.0,17.8],'storeroom',u)
D([xB2,27.5],1.0,'entrance')
D([1.7,yH1],0.85)
D([xv,27.5],0.85)
D([1.9,yH0],0.85)
D([-0.25,yH0],0.85)
D([-2.0,yH0],0.85)
D([-2.0,19.5],0.85)

# ---------- UNIT 1 (west, 4.5rm, 99) ----------
u=1; xw=-19.48; xe=-12.073; xv=-15.7; h0=22.0
W([[xv,yH1],[xv,Y1]],0.12)
W([[xw-0.4,yH1],[xe+0.4,yH1]],0.12)
W([[xw-0.4,h0],[xe+0.4,h0]],0.12)
W([[-17.88,h0],[-17.88,yH1]],0.12)     # kitchen | hall
W([[-13.673,h0],[-13.673,yH1]],0.12)   # hall | bath1
W([[xv,15.8],[xv,h0]],0.12)
W([[-11.973,15.8],[-11.973,yF]],0.12)
W([[-11.973,20.5],[-9.357,20.5]],0.12)
W([[-11.973,19.0],[-9.357,19.0]],0.15)
L([-17.6,27.5],'bedroom',u)
L([-13.9,27.5],'living',u)
L([-18.7,23.2],'kitchen',u)
L([-15.8,23.2],'corridor',u)
L([-12.9,23.2],'bathroom',u)
L([-17.6,19.0],'bedroom',u)
L([-13.9,19.0],'bedroom',u)
L([-10.6,21.5],'bathroom',u)
L([-10.6,19.7],'storeroom',u)
L([-10.6,17.8],'balcony',u)
D([xB1,27.5],1.0,'entrance')
D([-13.9,yH1],0.85)
D([xv,27.5],0.85)
D([-17.6,h0],0.85)
D([-13.9,h0],0.85)
D([-17.88,23.2],0.85)
D([-13.673,23.2],0.85)
D([-11.973,21.5],0.85)
D([-10.6,20.5],0.85)
D([-10.6,19.0],0.85)

# ---------- UNIT 2 (east, 4.5rm, 99) ----------
u=2; xw=6.182; xe=13.56; xv=9.9; h0=22.0
W([[xv,yH1],[xv,Y1]],0.12)
W([[xw-0.4,yH1],[xe+0.4,yH1]],0.12)
W([[xw-0.4,h0],[xe+0.4,h0]],0.12)
W([[7.78,h0],[7.78,yH1]],0.12)         # bath1 | hall
W([[11.96,h0],[11.96,yH1]],0.12)       # hall | kitchen
W([[xv,15.8],[xv,h0]],0.12)
W([[6.082,15.8],[6.082,yF]],0.12)
W([[3.442,20.5],[6.082,20.5]],0.12)
W([[3.442,19.0],[6.082,19.0]],0.15)
L([8.0,27.5],'living',u)
L([11.7,27.5],'bedroom',u)
L([7.0,23.2],'bathroom',u)
L([9.9,23.2],'corridor',u)
L([12.8,23.2],'kitchen',u)
L([8.0,19.0],'bedroom',u)
L([11.7,19.0],'bedroom',u)
L([4.7,21.5],'bathroom',u)
L([4.7,19.7],'storeroom',u)
L([4.7,17.8],'balcony',u)
D([xA2,27.5],1.0,'entrance')
D([8.0,yH1],0.85)
D([xv,27.5],0.85)
D([8.0,h0],0.85)
D([11.7,h0],0.85)
D([7.78,23.2],0.85)
D([11.96,23.2],0.85)
D([6.082,21.5],0.85)
D([4.7,20.5],0.85)
D([4.7,19.0],0.85)

L([-10.5,23.0],'corridor')
L([4.3,22.9],'corridor')

if __name__=='__main__':
    rooms, free, wr, interior = geom.compute_rooms(FAC, walls, labels)
    net = geom.unit_net(rooms)
    print('UNIT NET:')
    for u in sorted(PROG):
        tgt=PROG[u]['net_area']; got=net.get(u,0)
        print(f'  u{u}: {got:.1f} / {tgt}  {100*(got-tgt)/tgt:+.1f}%')
    for r in rooms:
        if not r['poly']: print('  NO POLY', r['label'])
    facade_band=OUTLINE.difference(OUTLINE.buffer(-FAC,join_style=2))
    covered=unary_union([r['poly'] for r in rooms if r['poly']]+[wr,CORE_UNION,facade_band])
    print(f'coverage={covered.intersection(OUTLINE).area/OUTLINE.area*100:.1f}%')
    geom.render_svg(rooms,walls,doors,'/home/agent/work/plan.svg',FAC)
    out={'facade':FAC,
         'walls':[{'path':[unrot(p) for p in w['path']],'thickness':w['thickness']} for w in walls],
         'labels':[{'at':unrot(l['at']),'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in labels],
         'doors':[{'at':unrot(d['at']),'width':d['width'],'kind':d['kind']} for d in doors]}
    json.dump(out,open('/home/agent/work/layout.json','w'))
    print('wrote layout.json')
