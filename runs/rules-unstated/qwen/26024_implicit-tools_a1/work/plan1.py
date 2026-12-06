from build import compute, to_orig
import json

W=[]
def w(path,t=0.2): W.append((path,t))
# demising / core walls (rotated coords)
w([(0.6,4.0),(0.6,12.7)])            # 1 unit0|unit1 lower
w([(0.6,12.7),(3.46,12.7)])          # 2 hall south (hall|unit1)
w([(0.6,12.7),(0.6,14.18)])          # 3 hall west (hall|unit0)
w([(3.46,12.7),(3.46,14.18)])        # 4 hall east (hall|unit1)
w([(0.6,14.18),(1.54,14.18)])        # 5 hall NW
w([(2.87,14.18),(3.46,14.18)])       # 6 hall NE
w([(1.54,14.18),(1.54,17.82)])       # 7 strip west face
w([(2.87,14.18),(2.87,18.15)])       # 8 strip east face
w([(-3.6,15.15),(1.54,15.15)])       # 9 unit0|unit2 y15.15
w([(2.87,17.82),(7.1,17.82)])        # 10 unit1|unit3 y17.82 east
w([(0.17,18.15),(0.17,21.88)])       # 12 stair west face (unit2)
w([(0.17,21.88),(0.17,26.9)])        # 13 unit2|unit3 above stair
w([(0.17,21.88),(3.46,21.88)])       # 14 stair north face (unit3)
w([(3.46,18.15),(3.46,21.88)])       # 15 stair east face (unit3)

L=[
 {'at':(-1.5,9.0),'type':'living','unit':0},
 {'at':(5.0,9.0),'type':'living','unit':1},
 {'at':(-5.0,22.0),'type':'living','unit':2},
 {'at':(8.0,22.0),'type':'living','unit':3},
 {'at':(2.0,13.4),'type':'corridor'},
]
cells,ua,ca,cov,unl = compute(W,L,[])
