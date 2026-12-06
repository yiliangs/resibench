import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
theta = math.radians(62.24)
d = (math.cos(theta), math.sin(theta))
p = (math.sin(theta), -math.cos(theta))
def xy(u, v):
    return (round(u*d[0]+v*p[0], 2), round(u*d[1]+v*p[1], 2))
def to_uv(x, y):
    return (x*d[0]+y*d[1], x*p[0]+y*p[1])

FACADE = 0.45
walls = []; labels = []; doors = []
def W(path, t=0.15): walls.append((path, t))
def L(at, typ, unit=None): labels.append((at, typ, unit))
def D(at, w=0.85, kind='room'): doors.append((at, w, kind))
def ring(u0, v0, u1, v1, t=0.12):
    W([(u0,v0),(u1,v0),(u1,v1),(u0,v1),(u0,v0)], t)

TOP = 8.3          # side-unit top boundary
CW  = 8.35         # corridor main lower wall
CB  = 8.4          # corridor main bottom (clear)

# ---------------- Unit 0 (S0, 2.5-room, 71) ----------------
W([(7.8,-3.0),(7.8,10.5)], 0.2)
W([(14.64,-1.6),(14.64,10.5)], 0.2)
W([(11.1,-3.0),(11.1,1.6)])
W([(7.8,1.6),(14.64,1.6)])
W([(10.0,1.6),(10.0,5.6)])
W([(7.8,5.6),(14.64,5.6)])
W([(11.7,5.6),(11.7,10.5)])
L((9.4,-0.5),'bedroom',0); L((12.9,-0.5),'bathroom',0)
L((12.2,3.6),'corridor',0); L((8.8,3.6),'storeroom',0)
L((9.7,7.8),'living',0); L((13.1,7.8),'kitchen',0)
D((14.64,3.6),1.0,'entrance')
D((10.5,1.6)); D((13.0,1.6)); D((10.8,5.6)); D((13.0,5.6)); D((10.0,3.6))
D((7.8,7.8),0.9)                          # living -> loggia
W([(14.35,5.16),(14.35,6.73)])
W([(14.35,5.16),(14.64,5.16)])
W([(14.35,6.73),(14.64,6.73)])
W([(14.52,5.16),(14.52,6.73)], 0.12)
L((6.9,0.0),'balcony',0)
ring(5.63,3.38,6.48,3.59)

# ---------------- Unit 4 (S3, 2.5-room, 73) ----------------
W([(58.90,-1.55),(58.90,8.2)], 0.25)
W([(65.3,-3.0),(65.3,10.5)], 0.2)
W([(59.0,1.4),(65.3,1.4)])
W([(62.4,-3.0),(62.4,1.4)])
W([(61.2,1.4),(61.2,4.1)])
W([(59.2,1.4),(59.2,4.1)])
W([(59.2,4.1),(61.2,4.1)])
W([(59.18,5.8),(65.3,5.8)])
W([(63.0,5.8),(63.0,10.5)])
L((60.7,-0.6),'bedroom',4); L((63.9,-0.6),'bathroom',4)
L((63.0,3.6),'corridor',4); L((60.1,2.7),'storeroom',4)
L((61.0,7.9),'living',4); L((64.2,7.9),'kitchen',4)
D((58.90,4.6),1.0,'entrance')
D((61.8,1.4)); D((63.9,1.4)); D((61.0,5.8)); D((64.2,5.8)); D((60.0,4.1))
D((65.3,7.9),0.9)                         # living -> loggia
W([(59.14,1.4),(59.14,4.02)])
W([(58.78,4.02),(59.14,4.02)])
W([(59.18,5.3),(59.18,6.91)])
W([(58.78,5.3),(59.18,5.3)])
W([(58.78,6.91),(59.18,6.91)])
W([(59.06,5.3),(59.06,6.91)], 0.12)
L((66.4,0.0),'balcony',4)
W([(67.04,3.70),(67.04,3.83)])
W([(67.04,3.70),(68.3,3.70)])
W([(67.04,3.83),(68.3,3.83)])

# ---------------- side units ----------------
def side_unit(unit, u0, u1, side, shafts):
    if side=='left':
        leg0, leg1 = u0, u0+1.68
        k0, k1 = u0+1.68, u0+5.7
        b0, b1 = u0+5.7, u1
        e_u = u0+0.88
        w1, w2, w3, w4 = u0+3.0, u0+3.2, u0+6.2, u0+6.4
        kit_door = u0+5.0
        bath_door = (b0+b1)/2
    else:
        leg0, leg1 = u1-1.52, u1
        k0, k1 = u0, u0+3.5
        b0, b1 = u0+3.5, u1-1.52
        e_u = u1-0.82
        w1, w2, w3, w4 = u0+2.8, u0+3.0, u0+6.2, u0+6.4
        kit_door = u0+2.35
        bath_door = (b0+b1)/2
    # facade band
    W([(u0,2.6),(u1,2.6)])
    W([(w2,-3.0),(w2,2.6)]); W([(w4,-3.0),(w4,2.6)])
    L(((u0+w1)/2,-0.1),'bedroom',unit)
    L(((w2+w3)/2,-0.1),'living',unit)
    L(((w4+u1)/2,-0.1),'bedroom',unit)
    D(((u0+w1)/2,2.6)); D(((w2+w3)/2,2.6)); D(((w4+u1)/2,2.6))
    # hall band + leg
    W([(leg1 if side=='left' else leg0,4.3),(u1 if side=='left' else u0,4.3)])
    W([(leg1,4.3),(leg1,TOP+0.05)] if side=='left' else [(leg0,4.3),(leg0,TOP+0.05)])
    W([(leg0,6.55),(leg1,6.55)])
    L(((leg1+ (u1 if side=='left' else leg0))/2, 3.45),'corridor',unit)
    D((e_u,6.55),1.0,'entrance')
    # kitchen + storage above
    W([(k1,4.3),(k1,TOP+0.05)])
    W([(k0,6.9),(k1,6.9)])
    L(((k0+k1)/2,5.6),'kitchen',unit)
    L(((k0+k1)/2,7.6),'storeroom',unit)
    D((kit_door,4.3)); D(((k0+k1)/2,6.9))
    if side=='left':
        D((leg1,5.4))                     # kitchen from hall leg
        L(((b0+b1)/2,6.3),'bathroom',unit)
        D((bath_door,4.3))
    else:
        W([(b0,6.9),(b1,6.9)])
        L(((b0+b1)/2,5.6),'dining',unit)
        L(((b0+b1)/2,7.6),'bathroom',unit)
        D((bath_door,4.3)); D((leg0,5.4)); D(((b0+b1)/2,6.9))
    for (a,b,c,e) in shafts:
        if a < u0+0.5:   # big shaft at demising edge: tie west to demising wall
            W([(c,4.3),(c,e)])
            W([(u0-0.1,e),(c,e)])
        else:
            W([(a,4.3),(a,e)]); W([(c,4.3),(c,e)]); W([(a,e),(c,e)])

side_unit(1, 17.32, 26.12, 'left', [(21.82,4.25,21.97,5.05)])
side_unit(2, 26.58, 35.32, 'right', [(30.72,4.26,30.87,5.11)])
side_unit(3, 38.19, 46.91, 'left', [(42.65,4.29,42.82,5.21)])
side_unit(5, 47.37, 56.18, 'right', [(51.55,4.29,51.69,5.22)])

W([(26.35,-3.0),(26.35,TOP+0.05)], 0.45)
W([(47.14,-3.0),(47.14,TOP+0.05)], 0.45)
W([(17.22,-1.6),(17.22,10.5)], 0.2)
W([(35.40,-1.6),(35.40,10.5)], 0.25)
W([(38.10,-1.6),(38.10,10.5)], 0.25)
W([(56.26,-1.6),(56.26,10.5)], 0.25)

# ---------------- public corridors ----------------
def corridor(bl0, bl1, br0, br1, stair_l, stair_r):
    W([(bl1,CW),(br0,CW)])
    W([(bl1,6.55),(bl1,CW)]); W([(br0,6.55),(br0,CW)])
    L(((bl1+br0)/2, 9.1),'corridor')
    D((stair_l,7.2),1.2); D((stair_r,7.2),1.2)
corridor(17.32,19.0, 33.8,35.32, 17.22, 35.40)
corridor(38.19,39.87, 54.66,56.18, 38.10, 56.26)

# stair gap walls
W([(14.64,-1.54),(17.12,-1.54)], 0.15)
W([(14.67,7.97),(17.12,7.97)], 0.15)
W([(35.52,-1.55),(37.99,-1.55)], 0.3)
W([(35.52,8.08),(37.99,8.08)], 0.15)
W([(56.38,-1.42),(58.83,-1.42)], 0.25)
W([(56.38,8.21),(58.83,8.21)], 0.15)

out = {'facade': FACADE,
       'walls': [{'path':[xy(*q) for q in path], 'thickness':t} for path,t in walls],
       'labels': [{'at':xy(*at), 'type':typ, **({'unit':unit} if unit is not None else {})} for at,typ,unit in labels],
       'doors': [{'at':xy(*at), 'width':w, 'kind':k} for at,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))

# ---------------- rough area estimate (uv frame) ----------------
outline = Polygon([to_uv(*q) for q in DATA['outline']])
inner = outline.buffer(-FACADE, join_style=2)
def core_uv(c):
    pg = c['polygon']
    if isinstance(pg, list): return Polygon([to_uv(*q) for q in pg])
    return Polygon([to_uv(*q) for q in pg['exterior']], [[to_uv(*q) for q in h] for h in pg.get('holes',[])])
core_u = unary_union([core_uv(c) for c in DATA['cores']])
def area(rect):
    return box(*rect).intersection(inner).difference(core_u).area
rooms = {
 0: [('bedroom',(7.8,-3,11.1,1.6)),('bathroom',(11.1,-3,14.64,1.6)),('corridor',(10.0,1.6,14.64,5.6)),('storeroom',(7.8,1.6,10.0,5.6)),('living',(7.8,5.6,11.7,10.5)),('kitchen',(11.7,5.6,14.64,10.5))],
 4: [('bedroom',(58.93,-3,62.4,1.4)),('bathroom',(62.4,-3,65.3,1.4)),('corridor',(58.93,1.4,65.3,5.8)),('storeroom',(59.2,1.4,61.2,4.1)),('living',(58.93,5.8,63.0,10.5)),('kitchen',(63.0,5.8,65.3,10.5))],
}
def side_rooms(u0,u1,side):
    if side=='left':
        return [('bedroom',(u0,-3,u0+3.2,2.6)),('living',(u0+3.2,-3,u0+6.6,2.6)),('bedroom',(u0+6.6,-3,u1,2.6)),
                ('corridor',(u0,2.6,u1,4.3)),('corridor',(u0,4.3,u0+1.68,TOP)),
                ('kitchen',(u0+1.68,4.3,u0+5.7,6.9)),('storeroom',(u0+1.68,6.9,u0+5.7,TOP)),
                ('bathroom',(u0+5.7,4.3,u1,TOP))]
    return [('bedroom',(u0,-3,u0+3.0,2.6)),('living',(u0+3.0,-3,u0+6.4,2.6)),('bedroom',(u0+6.4,-3,u1,2.6)),
            ('corridor',(u0,2.6,u1,4.3)),('corridor',(u1-1.52,4.3,u1,TOP)),
            ('kitchen',(u0,4.3,u0+3.5,6.9)),('storeroom',(u0,6.9,u0+3.5,TOP)),
            ('bathroom',(u0+3.5,4.3,u1-1.52,6.9)),('dining',(u0+3.5,6.9,u1-1.52,TOP))]
rooms[1]=side_rooms(17.32,25.95,'left'); rooms[2]=side_rooms(26.15,35.32,'right')
rooms[3]=side_rooms(38.19,46.82,'left'); rooms[5]=side_rooms(47.02,56.18,'right')
targets={0:71,1:82,2:82,3:83,4:73,5:82}
for u,rs in rooms.items():
    gross = sum(area(r) for _,r in rs)
    print('unit',u,'gross',round(gross,1),'target',targets[u],'gross-dev',round(100*(gross/targets[u]-1),1))
corr = area((19.0,CB,33.8,10.5))+area((17.32,6.6,19.0,10.5))+area((33.8,6.6,35.32,10.5))
corr += area((40.0,CB,54.5,10.5))+area((38.19,6.6,40.0,10.5))+area((54.5,6.6,56.18,10.5))
print('corridor approx', round(corr,1), 'cap', round(0.087*793.56,1))
