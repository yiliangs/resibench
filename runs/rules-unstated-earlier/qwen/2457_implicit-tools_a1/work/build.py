import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
d = np.array([19.5-14.15, 2.44-0.0]); theta = math.atan2(d[1], d[0])
c, s = math.cos(theta), math.sin(theta)
R = np.array([[c, s], [-s, c]]); Ri = np.array([[c, -s], [s, c]])
def tf(p): return np.array(p) @ R.T
def itf(p): return np.array(p) @ R
outline_uv = Polygon(tf(data['outline']))
FAC = 0.30
interior = outline_uv.buffer(-FAC, join_style=2)
cores_uv = []
for core in data['cores']:
    p = core['polygon']
    if isinstance(p, dict):
        cores_uv.append(Polygon(tf(p['exterior']), [tf(h) for h in p['holes']]))
    else:
        cores_uv.append(Polygon(tf(p)))
cores_union = unary_union(cores_uv)

# ---- parameters (uv frame) ----
P = dict(
    vB=8.75, vT=9.95,          # corridor south/north
    uL=12.4, uR=25.4,          # corridor west/east ends
    usplit=18.9,               # unit0/1 split above corridor ; unit2/3 south split
    vfl=0.0,                   # flank block / strip boundary (units 2,3)
    z0n=4.6, z1n=4.6,          # north flank strips bottom (units 0,1)
    coreW=16.16, coreE=21.68,
    midW=9.57, midE=28.22,
    vbot=-2.86, vext=-5.87, extW=12.87, extE=24.94,
    bandN=14.66, bandS=8.68, bandW=6.55, bandE=31.25,
)
def rect(u0,v0,u1,v1): return box(u0,v0,u1,v1)

# unit envelopes (gross, centerline-ish); we will carve rooms with walls
def envelopes(P):
    e0 = unary_union([rect(P['bandW'],P['vT'],P['usplit'],P['bandN']),
                      rect(P['bandW'],P['bandS'],P['uL'],P['vT']),
                      rect(P['midW'],P['z0n'],P['uL'],P['bandS'])])
    e1 = unary_union([rect(P['usplit'],P['vT'],P['bandE'],P['bandN']),
                      rect(P['uR'],P['bandS'],P['bandE'],P['vT']),
                      rect(P['uR'],P['z1n'],P['midE'],P['bandS'])])
    e3 = unary_union([rect(P['midW'],P['vbot'],P['coreW'],P['vfl']),
                      rect(P['uL'],P['vfl'],P['coreW'],P['vB']),
                      rect(P['extW'],P['vext'],P['usplit'],P['vbot'])])
    e2 = unary_union([rect(P['coreE'],P['vbot'],P['midE'],P['vfl']),
                      rect(P['coreE'],P['vfl'],P['uR'],P['vB']),
                      rect(P['usplit'],P['vext'],P['extE'],P['vbot'])])
    return [e0,e1,e2,e3]

# ---- walls list (uv) ----
def walls(P):
    W=[]
    def add(path,t): W.append((path,t))
    vB,vT,uL,uR,us=P['vB'],P['vT'],P['uL'],P['uR'],P['usplit']
    cW,cE,vfl=P['coreW'],P['coreE'],P['vfl']
    # corridor north wall (separates corridor from units0/1 above)
    add([(uL,vT),(uR,vT)],0.2)
    # corridor end walls
    add([(uL,vB),(uL,vT)],0.2)
    add([(uR,vB),(uR,vT)],0.2)
    # corridor south wall: from uL to stair landing west (17.31), open 17.31-20.71, then 20.71-uR
    add([(uL,vB),(17.31,vB)],0.2)
    add([(20.71,vB),(uR,vB)],0.2)
    # unit0/1 split above corridor
    add([(us,vT),(us,P['bandN'])],0.2)
    # unit0 lower-band east edge vs corridor end already uL; unit0 lower band south of vT west part is facade
    # unit1 lower band west edge uR (corridor end) done; unit1 lower band bottom vbandS facade
    # demising unit1 lower band vs unit2 strip top: at vB for u in [uR, midE]? unit2 strip east=uR, so no.
    # core adjacency walls (unit3 west of core, unit2 east of core)
    add([(cW,P['vbot']),(cW,vB)],0.15)
    add([(cE,P['vbot']),(cE,vB)],0.15)
    # unit0/1 north-flank strip bottom vs remaining flank pockets
    add([(P['midW'],P['z0n']),(uL,P['z0n'])],0.2)
    add([(uR,P['z1n']),(P['midE'],P['z1n'])],0.2)
    # unit3 strip west edge uL from vfl to vB (vs unused west pocket? unit3 strip u[uL,cW]) -> west edge uL faces unit0? unit0 lower band ends uL at v>=bandS; below bandS west of uL is midW..uL region = unit3 block only below vfl. between vfl and bandS west of uL (midW..uL) unused pocket -> wall
    add([(uL,vfl),(uL,vB)],0.2)
    # unit2 strip east edge uR from vfl to vB (vs unused east pocket / unit1 lower band)
    add([(uR,vfl),(uR,vB)],0.2)
    # flank block/strip boundary vfl: unit3 block top vfl for u[midW,cW]; strip sits u[uL,cW] above vfl.
    add([(P['midW'],vfl),(uL,vfl)],0.2)   # unit3 block top west part (vs unused pocket above)
    add([(uR,vfl),(P['midE'],vfl)],0.2)   # unit2 block top east part
    # south split us from vext up through core zone to seal west/east
    add([(us,P['vext']),(us,6.7)],0.2)
    # seal central-south pocket bottom from extensions
    add([(cW,P['vbot']),(cE,P['vbot'])],0.2)
    # unit3 block east edge cW from vbot to vfl (vs central-south unused pocket)
    add([(cW,P['vbot']),(cW,vfl)],0.2)
    add([(cE,P['vbot']),(cE,vfl)],0.2)
    return W

def wall_band(path,t):
    if t==0: return LineString(path)
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

def build(P):
    W=walls(P)
    bands=unary_union([wall_band(p,t) for p,t in W if t>0])
    free = interior.difference(bands).difference(cores_union)
    return W, free

def regions(free):
    if free.geom_type=='Polygon': return [free]
    return list(free.geoms)

if __name__=='__main__':
    W,free=build(P)
    regs=regions(free)
    envs=envelopes(P)
    print('n regions',len(regs))
    for i,e in enumerate(envs):
        # net area of envelope intersect free
        a=e.intersection(free).area
        print('unit',i,'gross',round(e.area,2),'net-in-env',round(a,2))
    print('total free',round(free.area,2))
    # list regions with centroid and area, and which envelope contains centroid
    for r in sorted(regs,key=lambda r:-r.area):
        cp=r.representative_point()
        owner=[i for i,e in enumerate(envs) if e.contains(cp)]
        print(round(r.area,2), [round(v,2) for v in (cp.x,cp.y)], 'owner',owner)
