import json, math
from shapely.geometry import Polygon

rot = 9.83903738600103
c = math.cos(math.radians(rot)); s = math.sin(math.radians(rot))
def inv(p):
    return (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)
def r2(p):
    return [round(p[0],2), round(p[1],2)]

walls = []
def W(path, t):
    walls.append((path, t))

# boundary / demising
W([(2.90,7.60),(12.10,7.60)], 0.15)
W([(-0.06,11.90),(7.30,11.90)], 0.15)
W([(2.90,7.60),(2.90,11.90)], 0.15)
W([(7.30,7.60),(7.30,11.90)], 0.15)
# unit0 internal
W([(3.40,2.30),(3.40,6.40)], 0.12)      # bedA east
W([(-0.20,6.40),(5.60,6.40)], 0.12)     # bedA+bath top / hall
W([(-0.20,7.60),(2.90,7.60)], 0.12)     # hall / bedB
W([(5.60,2.30),(5.60,6.40)], 0.12)      # bath east / hall strip
W([(6.90,2.30),(6.90,4.80)], 0.12)      # kitchen west / hall strip
W([(6.90,4.80),(6.90,7.60)], 0.12)      # living west / hall strip
W([(6.90,4.80),(9.60,4.80)], 0.12)      # kitchen top / living
W([(9.60,2.30),(9.60,4.80)], 0.12)      # kitchen east / living
# unit1 internal
W([(5.60,11.90),(5.60,16.70)], 0.12)    # living east
W([(5.60,13.40),(9.30,13.40)], 0.12)    # bedA south / hall
W([(9.30,13.40),(12.10,13.40)], 0.12)   # kitchen south / hall
W([(9.30,13.40),(9.30,16.70)], 0.12)    # bedA east / kitchen
W([(10.30,11.90),(10.30,13.40)], 0.12)  # hall east / bath
W([(7.30,11.90),(12.10,11.90)], 0.12)   # bedB top / hall+bath

# shaft ring only (stair opens to corridor: no ring)
shaft = [(5.98,4.671),(6.152,4.67),(6.154,2.498),(5.971,2.497),(5.972,4.426),(5.981,4.427)]
ring = Polygon(shaft).simplify(0.03).buffer(0.075, join_style=2).exterior.coords
W([tuple(p) for p in ring], 0.15)

labels_rot = [
    ((1.7,4.4),'bedroom',0),
    ((1.4,9.7),'bedroom',0),
    ((10.3,6.2),'living',0),
    ((8.2,3.6),'kitchen',0),
    ((4.5,4.4),'bathroom',0),
    ((2.0,7.0),'corridor',0),
    ((3.5,10.0),'corridor',None),
    ((2.7,14.3),'living',1),
    ((7.4,15.0),'bedroom',1),
    ((8.5,9.5),'bedroom',1),
    ((10.7,15.0),'kitchen',1),
    ((11.2,12.6),'bathroom',1),
    ((8.0,12.6),'corridor',1),
]
doors_rot = [
    ((3.6,7.60),0.95,'entrance'),
    ((6.5,11.90),0.95,'entrance'),
    ((1.7,6.40),0.85,'room'),
    ((1.4,7.60),0.85,'room'),
    ((5.60,5.60),0.85,'room'),
    ((6.90,3.60),0.85,'room'),
    ((6.90,6.00),0.85,'room'),
    ((5.60,12.60),0.85,'room'),
    ((6.5,13.40),0.85,'room'),
    ((10.0,13.40),0.85,'room'),
    ((10.30,12.60),0.85,'room'),
    ((8.5,11.90),0.85,'room'),
]

def clean(path):
    pts = [r2(inv(p)) for p in path]
    out = []
    for p in pts:
        if not out or p != out[-1]:
            out.append(p)
    return out

out = {"facade":0.3,
       "walls":[{"path":clean(path),"thickness":t} for path,t in walls],
       "labels":[{"at":r2(inv(p)),"type":ty,**({"unit":u} if u is not None else {})} for p,ty,u in labels_rot],
       "doors":[{"at":r2(inv(p)),"width":w,"kind":k} for p,w,k in doors_rot]}
json.dump(out, open('/home/agent/work/layout.json','w'))
print("walls",len(walls),"labels",len(labels_rot),"doors",len(doors_rot))
