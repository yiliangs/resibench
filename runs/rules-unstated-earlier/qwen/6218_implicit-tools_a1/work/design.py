import json
from frame import to_world
from check import report

# ---- parameters (frame coords) ----
P = dict(v_lo=12.0, v_hi=14.3, Ue=45.65, a=15.97, b=26.78, c=12.85)

VL0 = 6.93      # left facade inner face (approx; bumps go lower)
VR1 = 20.35     # right facade inner face

def envelope_walls(P):
    v_lo, v_hi, Ue, a, b, c = P['v_lo'], P['v_hi'], P['Ue'], P['a'], P['b'], P['c']
    W = []
    def w(path, t): W.append((path, t))
    # lower core surround
    w([(0.37,13.285),(2.15,13.285)], 0.17)
    w([(2.15,13.295),(10.32,13.295)], 0.15)
    w([(0.37,11.285),(2.15,11.285)], 0.15)
    w([(2.225,11.36),(2.225,13.37)], 0.15)
    w([(0.295,11.36),(0.295,16.02)], 0.15)
    w([(0.37,16.095),(10.32,16.095)], 0.15)
    w([(10.395,13.37),(10.395,16.02)], 0.15)   # stair end (door)
    w([(10.32,v_lo-0.075),(10.32,13.295)], 0.15)
    w([(10.32,v_hi+0.075),(10.32,16.095)], 0.15)
    # corridor
    w([(10.32,v_lo-0.075),(Ue,v_lo-0.075)], 0.15)
    w([(10.32,v_hi+0.075),(32.5,v_hi+0.075)], 0.15)
    w([(38.96,v_hi+0.075),(Ue,v_hi+0.075)], 0.15)
    # stub + bump to upper stair
    w([(32.5,v_hi),(32.5,16.9)], 0.15)
    w([(32.5,16.975),(34.17,16.975)], 0.15)
    w([(34.095,15.4),(34.095,20.34)], 0.15)
    w([(34.17,15.475),(38.96,15.475)], 0.15)
    w([(39.035,v_hi),(39.035,20.34)], 0.15)
    w([(34.17,20.415),(38.96,20.415)], 0.15)
    # corridor end / T-TL
    w([(Ue,5.4),(Ue,v_hi+0.075)], 0.15)
    # unit demising
    w([(a,5.4),(a,v_lo-0.075)], 0.2)
    w([(b,5.4),(b,v_lo-0.075)], 0.2)
    w([(c,v_hi+0.075),(c,20.65)], 0.2)
    return W

def envelope_labels(P):
    a,b,c,Ue = P['a'],P['b'],P['c'],P['Ue']
    v_lo,v_hi = P['v_lo'],P['v_hi']
    L = []
    L.append({'at':(8.0,9.0),'type':'living','unit':1})   # BL
    L.append({'at':((a+b)/2,9.5),'type':'living','unit':3}) # ML
    L.append({'at':((b+Ue)/2,9.5),'type':'living','unit':0}) # TL
    L.append({'at':(6.0,18.5),'type':'living','unit':2})   # BR
    L.append({'at':((c+32.0)/2,17.5),'type':'living','unit':4}) # MR
    L.append({'at':((Ue+51.95)/2,(6.63+v_hi)/2),'type':'living','unit':5})  # T
    L.append({'at':(25.0,(v_lo+v_hi)/2),'type':'corridor'})
    return L

def env_doors(P):
    v_lo,v_hi=P['v_lo'],P['v_hi']
    return [
        {'at':(10.395,14.1),'width':0.95,'kind':'room'},  # stair->corridor
        {'at':(34.095,16.2),'width':0.95,'kind':'room'},  # corridor->upper stair
        {'at':(P['a']-3,(v_lo-0.075)),'width':0.95,'kind':'entrance'},
    ]

if __name__ == '__main__':
    W = envelope_walls(P)
    L = envelope_labels(P)
    report(W, L, [])
