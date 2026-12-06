from build import compute, to_orig
import json, sys

YE = float(sys.argv[1]) if len(sys.argv)>1 else 20.6   # unit1 north bite top
XN = float(sys.argv[2]) if len(sys.argv)>2 else 1.4    # north strip: corridor west of XN, unit3 east
X01 = float(sys.argv[3]) if len(sys.argv)>3 else 0.85    # unit0|unit1 split / hall west

W=[]
def w(path,t=0.18): W.append((path,t))
w([(X01,4.0),(X01,12.7)])
w([(X01,12.7),(3.46,12.7)])
w([(X01,12.7),(X01,14.18)])
w([(3.46,12.7),(3.46,14.18)])
w([(2.87,14.18),(3.46,14.18)])
w([(-1.0,14.18),(X01,14.18)])
w([(-2.85,15.15),(-1.0,15.15)])
w([(-1.0,14.18),(-1.0,15.15)])
w([(-2.85,17.82),(1.54,17.82)])
w([(2.87,14.18),(2.87,18.15)])     # strip east | unit1
w([(2.87,17.82),(3.46,17.82)])     # unit1 | unit3 sliver
w([(7.0,17.82),(7.0,YE)])          # unit1 bite east | unit3
w([(3.46,YE),(7.0,YE)])            # unit1 bite north | unit3
w([(0.17,18.15),(0.17,21.88)])     # stair west | unit2
w([(3.46,18.15),(3.46,21.88)])     # stair east | unit3
w([(0.17,21.88),(0.17,26.9)])      # north-lobby west | unit2
w([(XN,21.88),(XN,26.9)])          # north-lobby east | unit3 north strip
w([(XN,21.88),(3.46,21.88)])       # stair north face | unit3 north strip
w([(1.54,17.82),(1.54,18.15)])     # unit2 sliver | strip

L=[
 {'at':(-1.5,9.0),'type':'living','unit':0},
 {'at':(5.0,9.0),'type':'living','unit':1},
 {'at':(-5.0,22.0),'type':'living','unit':2},
 {'at':(8.0,22.0),'type':'living','unit':3},
 {'at':(2.0,13.4),'type':'corridor'},
 {'at':(0.3,16.5),'type':'corridor'},
 {'at':(0.9,24.0),'type':'corridor'},
]
cells,ua,ca,cov,unl = compute(W,L,[])
