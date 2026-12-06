from build import compute, to_orig
import plan2, json

W = list(plan2.W)
def w(path,t=0.08): W.append((path,t))
def wz(path): W.append((path,0.0))

# ---------------- UNIT 2 internal ----------------
w([(-5.5,17.8),(-5.5,21.4)])
w([(-5.5,22.4),(-5.5,27.5)])
w([(-9.4,21.4),(-1.5,21.4)])      # corridor band south (west part)
w([(-9.4,22.4),(0.1,22.4)])       # corridor band north
w([(-1.5,17.8),(-1.5,21.6)])      # bedC | entry
w([(-3.7,22.4),(-3.7,24.2)])      # bath | kitchen
w([(-5.5,24.2),(-1.5,24.2)])      # bath/kitchen | living
w([(-1.5,22.4),(-1.5,24.2)])      # kitchen | living east
# ---------------- UNIT 3 internal ----------------
w([(3.3,22.0),(13.0,22.0)])     # band south
w([(3.4,23.0),(13.0,23.0)])     # band north
w([(9.0,23.0),(9.0,27.5)])        # living | bedB
w([(9.0,19.5),(9.0,22.0)])       # bedC | bedA
w([(7.0,19.8),(9.1,19.8)])        # bedC | bedA extension
w([(3.56,21.9),(3.56,26.4)])        # north-strip | band/living/bath/bedC
w([(1.3,24.6),(3.6,24.6)])       # entry | bath
w([(5.6,23.0),(5.6,24.6)])        # kitchen | living
wz([(3.4,24.6),(5.7,24.6)])      # kitchen open to living
# ---------------- UNIT 1 internal ----------------
w([(3.0,4.5),(3.0,12.6)])         # west | east lower
w([(0.7,8.3),(3.0,8.3)])          # kitchen | bed2
w([(3.0,10.8),(7.1,10.8)])       # living | corridor/bath
w([(4.5,10.8),(4.5,12.6)])        # corridor | bath
w([(4.5,12.65),(6.7,12.65)])     # bath | beside-hall corridor
w([(2.7,15.0),(6.9,15.0)])      # corridor | bed1
# ---------------- UNIT 0 internal ----------------
w([(-1.3,11.2),(-1.3,15.2)])     # bath/kitchen | corridor
w([(-3.6,11.2),(plan2.X01+0.1,11.2)])      # living | north
w([(-3.6,12.8),(-1.3,12.8)])     # bath | kitchen

L=[
 # unit0
 {'at':(-1.4,8.5),'type':'living','unit':0},
 {'at':(-2.3,13.9),'type':'kitchen','unit':0},
 {'at':(-2.3,12.0),'type':'bathroom','unit':0},
 {'at':(-0.4,12.6),'type':'corridor','unit':0},
 # unit1
 {'at':(5.3,8.0),'type':'living','unit':1},
 {'at':(1.8,6.8),'type':'kitchen','unit':1},
 {'at':(1.8,10.5),'type':'bedroom','unit':1},
 {'at':(4.8,16.5),'type':'bedroom','unit':1},
 {'at':(5.5,11.7),'type':'bathroom','unit':1},
 {'at':(3.7,11.7),'type':'corridor','unit':1},
 # unit2
 {'at':(-7.2,24.4),'type':'bedroom','unit':2},
 {'at':(-7.2,19.8),'type':'bedroom','unit':2},
 {'at':(-3.5,19.8),'type':'bedroom','unit':2},
 {'at':(-4.6,23.3),'type':'bathroom','unit':2},
 {'at':(-2.6,23.3),'type':'kitchen','unit':2},
 {'at':(-2.5,25.3),'type':'living','unit':2},
 {'at':(-4.0,22.0),'type':'corridor','unit':2},
 # unit3
 {'at':(6.5,25.0),'type':'living','unit':3},
 {'at':(4.5,23.8),'type':'kitchen','unit':3},
 {'at':(10.8,24.7),'type':'bedroom','unit':3},
 {'at':(10.8,19.8),'type':'bedroom','unit':3},
 {'at':(5.5,20.9),'type':'bedroom','unit':3},
 {'at':(2.8,25.5),'type':'bathroom','unit':3},
 {'at':(2.8,23.0),'type':'corridor','unit':3},
 {'at':(7.0,22.5),'type':'corridor','unit':3},
 # public
 {'at':(2.0,13.4),'type':'corridor'},
 {'at':(0.3,16.5),'type':'corridor'},
 {'at':(1.0,24.0),'type':'corridor'},
]
D=[
 # entrances
 {'at':(-0.8,17.82),'width':1.0,'kind':'entrance'},   # u2 from west-gallery
 {'at':(3.2,12.7),'width':1.0,'kind':'entrance'},    # u1 from hall
 {'at':(plan2.X01,13.4),'width':1.0,'kind':'entrance'},    # u0 from hall
 {'at':(plan2.XN,24.0),'width':1.0,'kind':'entrance'},   # u3 from north-lobby
 # unit0 rooms
 {'at':(-0.4,11.2),'width':0.8,'kind':'room'},
 {'at':(-1.3,12.0),'width':0.7,'kind':'room'},
 {'at':(-1.3,13.4),'width':0.8,'kind':'room'},
 # unit1 rooms
 {'at':(3.0,11.7),'width':0.8,'kind':'room'},
 {'at':(3.0,7.0),'width':0.8,'kind':'room'},
 {'at':(3.7,10.8),'width':0.9,'kind':'room'},
 {'at':(4.5,11.7),'width':0.7,'kind':'room'},
 {'at':(4.5,15.0),'width':0.8,'kind':'room'},
 # unit2 rooms
 {'at':(-7.2,22.4),'width':0.8,'kind':'room'},
 {'at':(-7.2,21.4),'width':0.8,'kind':'room'},
 {'at':(-3.5,21.4),'width':0.8,'kind':'room'},
 {'at':(-4.6,22.4),'width':0.7,'kind':'room'},
 {'at':(-2.6,22.4),'width':0.8,'kind':'room'},
 {'at':(-0.7,22.4),'width':0.9,'kind':'room'},
 # unit3 rooms
 {'at':(4.5,23.0),'width':0.9,'kind':'room'},
 {'at':(5.5,22.0),'width':0.8,'kind':'room'},
 {'at':(11.0,23.0),'width':0.8,'kind':'room'},
 {'at':(11.0,22.0),'width':0.8,'kind':'room'},
 {'at':(2.8,24.6),'width':0.7,'kind':'room'},
 {'at':(3.56,22.5),'width':0.9,'kind':'room'},
]
def extend(path, e=0.07):
    if len(path)<2: return path
    if path[0]==path[-1]: return path
    p=list(path)
    import math
    ax,ay=p[0]; bx,by=p[1]
    d=math.hypot(bx-ax,by-ay) or 1
    p[0]=(ax-(bx-ax)/d*e, ay-(by-ay)/d*e)
    cx,cy=p[-2]; dx,dy=p[-1]
    d2=math.hypot(dx-cx,dy-cy) or 1
    p[-1]=(dx+(dx-cx)/d2*e, dy+(dy-cy)/d2*e)
    return p
W=[(extend(p),t) for p,t in W]
cells,ua,ca,cov,unl = compute(W,L,D)
json.dump(to_orig(W,L,D), open('/home/agent/work/layout.json','w'))
