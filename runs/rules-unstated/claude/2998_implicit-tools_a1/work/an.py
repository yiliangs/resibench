from inp import *
for deg in [18.9,28.1]:
    a=math.radians(-deg)
    print("frame",deg)
    print(" outline",[tuple(round(v,2) for v in rot(p,a)) for p in OUT])
    for c in CORES: print(" ",c['type'],[tuple(round(v,2) for v in rot(p,a)) for p in c['polygon']])
