import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

TH = 29.5
inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
cores = [Polygon(c['polygon']) for c in inp['cores']]

def rot(g): return affinity.rotate(g, -TH, origin=(0,0))
def irot(g): return affinity.rotate(g, TH, origin=(0,0))

O = rot(outline)
C = [rot(c) for c in cores]
interior = O.buffer(-0.3)
print('interior area', round(interior.area,2), 'bounds', [round(v,2) for v in interior.bounds])
for c in C: print('core', [round(v,2) for v in c.bounds], round(c.area,2))

# frame bounds (approx interior)
U0,U1 = 5.65, 23.80
V0,V1 = -2.81, 9.16

def region_net(regions, walls):
    # walls: list of (LineString, thickness)
    bands = unary_union([l.buffer(t/2, cap_style=2) for l,t in walls if t>0])
    out=[]
    for r in regions:
        rr = r.intersection(interior)
        rr = rr.difference(bands)
        for c in C: rr = rr.difference(c)
        out.append(rr.area)
    return out

def build(a, b, c):
    # regions to wall centrelines
    U2 = unary_union([box(U0,V0,a,V1), box(a,2.25,12.69,V1)])
    corr = unary_union([box(a,c,16.24,2.25), box(12.69,2.25,14.89,3.66)])
    U0r = box(a,V0,b,c)
    U1r = unary_union([box(16.24,c,U1,V1), box(b,V0,U1,c), box(14.76,5.15,16.24,8.98)])
    # demising walls (centreline) thickness 0.2
    W=[]
    def w(p,t): W.append((LineString(p),t))
    # U2 east / corridor west  u=a  v c..V1 (but v2.25..V1 is U2 internal strip boundary handled separately)
    w([(a,c),(a,2.25)],0.2)            # corridor west end (U2 entrance wall)
    w([(a,2.25),(12.69,2.25)],0.2)     # corridor north / U2 mid-north south
    w([(a,c),(16.24,c)],0.2)           # corridor south / U0 north
    w([(16.24,c),(16.24,2.25)],0.2)    # corridor east end (U1 entrance wall)
    w([(12.69,2.25),(12.69,3.66)],0.2) # landing west
    w([(14.89,2.25),(14.89,3.66)],0.12)# landing east / elevator west (core wall)
    # U0 east / U1  u=b v V0..c
    w([(b,V0),(b,c)],0.2)
    # U1 west boundary along cores u=16.24 v 2.25..5.15 (core walls) and notch
    w([(16.24,2.25),(16.24,5.15)],0.12)
    w([(14.76,5.15),(16.24,5.15)],0.12) # notch south (stair)
    w([(14.76,5.15),(14.76,8.98)],0.12) # notch west (stair)
    # stair south core wall v3.66 u12.69..16.24
    w([(12.69,3.66),(16.24,3.66)],0.12)
    # stair west core wall u12.69 v3.66..8.98
    w([(12.69,3.66),(12.69,8.98)],0.12)
    # stair north gap fill v9.07 u12.69..14.76
    w([(12.69,9.07),(14.76,9.07)],0.2)
    # elevator/stair gap fill v3.585 u14.89..16.24
    w([(14.89,3.585),(16.24,3.585)],0.15)
    # elevator south core wall v2.25 u14.89..16.24
    w([(14.89,2.25),(16.24,2.25)],0.12)
    # U2 internal strip boundary u=a v2.25..V1 (0.12) - include for net
    w([(a,2.25),(a,V1)],0.12)
    regions=[U0r,U1r,U2]
    nets = region_net(regions,W)
    corrnet = region_net([corr],W)[0]
    return nets, corrnet

for (a,b,c) in [(8.0,20.3,0.7),(8.0,21.0,0.7),(8.0,20.0,0.5),(8.2,20.5,0.6),(8.0,19.5,0.4)]:
    nets,corr = build(a,b,c)
    print(f'a={a} b={b} c={c}  U0={nets[0]:.1f} U1={nets[1]:.1f} U2={nets[2]:.1f} corr={corr:.1f} sum={sum(nets):.1f}')
