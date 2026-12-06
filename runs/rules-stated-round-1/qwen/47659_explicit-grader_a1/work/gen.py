import json, math

data = json.load(open('input.json'))
outline = data['outline']
edges = []
n = len(outline)
for i in range(n):
    x1,y1 = outline[i]; x2,y2 = outline[(i+1)%n]
    L = math.hypot(x2-x1, y2-y1)
    ang = math.degrees(math.atan2(y2-y1, x2-x1)) % 90
    edges.append((L, ang))
cands = [(L,a) for L,a in edges if 70 < a < 85]
ang = sum(L*a for L,a in cands)/sum(L for L,_ in cands)
theta = math.radians(ang-90)
c,s = math.cos(-theta), math.sin(-theta)
def inv(p):
    x,y = p
    return (round(x*c + y*s, 2), round(-x*s + y*c, 2))

walls = [
 ([[4.35,5.8],[4.35,10.95]], 0.15),
 ([[6.6,5.8],[6.6,17.1]], 0.2),
 ([[13.65,5.8],[13.65,17.1]], 0.2),
 ([[11.02,9.51],[11.02,11.18]], 0.16),
 ([[9.28,9.45],[9.28,11.18]], 0.16),
 ([[8.19,11.18],[8.19,12.65]], 0.16),
 ([[8.79,12.6],[8.79,16.9]], 0.16),
 ([[11.54,12.65],[11.54,17.3]], 0.16),
 ([[15.85,5.8],[15.85,13.55]], 0.15),
 ([[6.6,7.85],[13.65,7.85]], 0.15),
 ([[6.6,9.45],[9.28,9.45]], 0.15),
 ([[4.35,8.2],[6.6,8.2]], 0.15),
 ([[-1.85,10.95],[6.6,10.95]], 0.15),
 ([[6.6,11.18],[12.03,11.18]], 0.14),
 ([[8.19,12.65],[13.65,12.65]], 0.16),
 ([[11.54,15.0],[13.65,15.0]], 0.15),
 ([[13.65,9.25],[15.85,9.25]], 0.15),
 ([[13.65,13.55],[15.85,13.55]], 0.15),
 ([[15.85,12.55],[21.4,12.55]], 0.15),
]
labels = [
 ((2.0,8.5),'living',0),
 ((2.5,13.5),'bedroom',0),
 ((5.4,7.0),'kitchen',0),
 ((5.4,9.5),'corridor',0),
 ((7.9,10.3),'bathroom',0),
 ((7.6,14.5),'storeroom',0),
 ((10.0,7.0),'balcony',0),
 ((10.0,8.6),'corridor',None),
 ((14.7,7.7),'kitchen',1),
 ((14.7,11.3),'corridor',1),
 ((18.5,9.0),'living',1),
 ((18.0,14.3),'bedroom',1),
 ((12.6,13.8),'bathroom',1),
 ((12.6,16.0),'storeroom',1),
]
doors = [
 ((6.6,8.8),1.0,'entrance'),
 ((4.35,9.5),0.9,'room'),
 ((5.5,8.2),0.9,'room'),
 ((6.6,10.4),0.8,'room'),
 ((5.5,10.95),0.9,'room'),
 ((6.6,14.0),0.8,'room'),
 ((6.6,7.1),0.8,'room'),
 ((13.65,10.3),1.0,'entrance'),
 ((14.7,9.25),0.9,'room'),
 ((15.85,10.5),0.9,'room'),
 ((14.7,13.55),0.9,'room'),
 ((13.65,13.0),0.8,'room'),
 ((13.65,15.9),0.8,'room'),
]
out = {"facade": 0.3,
 "walls": [{"path":[inv(p) for p in path], "thickness": t} for path,t in walls],
 "labels": [{"at": inv(p), "type": ty, **({} if u is None else {"unit": u})} for p,ty,u in labels],
 "doors": [{"at": inv(p), "width": w, "kind": k} for p,w,k in doors]}
json.dump(out, open('layout.json','w'))
print("written")
