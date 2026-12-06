import json
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from geom import OUT, CORES, spaces

FAC = 0.45
T = 0.25
W = []
def w(path, t=T):
    W.append({"path": [[round(x,2),round(y,2)] for x,y in path], "thickness": t})

# --- demising / corridor walls ---
w([[9.88,10.05],[9.88,21.64]])            # U3 | corridor A
w([[11.88,10.05],[11.88,14.46]])          # corridor A | balcony/unused
w([[11.88,16.96],[11.88,21.64]])          # corridor A | U1
w([[11.88,14.46],[17.75,14.46]])          # connector south
w([[11.88,16.96],[17.75,16.96]])          # connector north
w([[9.88,21.64],[17.75,21.64]])           # corridor A north / U1 hall south
w([[17.75,16.96],[17.75,20.66]])          # stair west face (upper)
w([[17.75,20.66],[17.75,22.1]])           # landing west
w([[17.75,22.1],[19.87,22.1]])            # landing north (U1 entrance)
w([[17.75,14.46],[22.55,14.46]])          # stair south face
w([[22.55,14.46],[22.55,16.0]])           # stair east face (U0 entrance)
w([[22.55,16.0],[28.9,16.0]])             # U0 | corridor B
w([[22.55,17.5],[28.9,17.5]])             # corridor B | U2 strip
w([[22.55,17.5],[22.55,20.6]])            # stair east face | U2 strip/bed3
w([[28.9,14.06],[28.9,17.5]])             # U0|U2 then corridor B|U2 entrance
w([[28.9,19.0],[28.9,25.06]])             # U2 bath/kitchen | hall
# --- balcony (U0) ---
w([[11.88,13.5],[16.23,13.5]])
w([[16.23,10.05],[16.23,14.06]])          # balcony | U0 hall2/storage
# --- U0 internal ---
w([[16.23,4.3],[25.3,4.3]])               # bedA/bedB | hall1
w([[17.35,6.1],[23.5,6.1]])               # bedC/bath1 | hall1
w([[19.9,0.0],[19.9,4.3]])                # bedA|bedB
w([[20.3,6.1],[20.3,11.0]])               # bedC|baths
w([[20.3,8.3],[23.5,8.3]])                # bath1|bath2
w([[23.5,6.1],[23.5,11.0]])               # baths | hall vert
w([[16.23,11.0],[23.5,11.0]])             # bedC/bath2 | hall2
w([[17.35,10.5],[17.35,11.0]])            # bedC west pocket
w([[16.23,12.2],[19.9,12.2]])             # hall2 | storage
w([[19.9,12.2],[19.9,14.46]])             # storage | hall widen / unused
w([[11.88,14.06],[19.9,14.06]])           # storage | unused/sliver
w([[25.3,0.0],[25.3,16.0]])               # living/bedD/kitchen | hall
w([[25.3,7.0],[28.9,7.0]])                # living|bedD
w([[25.3,11.0],[28.9,11.0]])              # bedD|kitchen
# --- U1 internal ---
w([[11.88,19.0],[17.75,19.0]])            # strip | unused
w([[14.0,19.0],[14.0,21.64]])             # bath3|storage
w([[9.88,23.5],[19.87,23.5]])             # hall | living/kitchen
w([[16.19,23.5],[16.19,28.73]])           # living | kitchen/bed3
w([[16.19,26.5],[19.87,26.5]])            # kitchen|bed3
w([[10.34,28.73],[16.19,28.73]])          # living | bed1/bed2
w([[13.3,28.73],[13.3,34.62]])            # bed1|bed2
w([[16.19,28.73],[16.19,33.57]])          # bed2 | bed3/bath4
w([[16.19,31.0],[20.98,31.0]])            # bed3|bath4
# --- U2 internal ---
w([[22.55,19.0],[28.9,19.0]])             # strip | bed3/storage/bath1
w([[24.5,19.0],[24.5,20.6]])              # bed3 ext | storage
w([[24.5,20.6],[26.7,20.6]])              # storage | bed3
w([[26.7,19.0],[26.7,25.06]])             # storage/bed3 | bath1/kitchen
w([[26.7,21.5],[28.9,21.5]])              # bath1 | kitchen
w([[30.9,14.06],[30.9,25.06]])            # hall | living/bed1
w([[30.9,20.5],[36.99,20.5]])             # living | bed1/bed2
w([[34.0,20.5],[34.0,26.15]])             # bed1|bed2
w([[28.9,20.0],[30.0,20.0]])              # hall | bath2
w([[30.0,20.0],[30.0,22.0]])              # bath2 | hall bypass
w([[28.9,22.0],[30.0,22.0]])              # bath2 | hall north
w([[28.9,25.06],[30.9,25.06]])            # hall north | bed1 ext
# --- U3 internal ---
w([[0.0,12.8],[9.88,12.8]])               # bed2/kitchen/bath | hall
w([[0.0,14.0],[7.0,14.0]])                # hall | living/storage
w([[5.0,14.0],[5.0,21.64]])               # living | storage/bed1
w([[7.0,14.0],[7.0,17.6]])                # storage | hall vert
w([[5.0,17.6],[9.88,17.6]])               # storage/bed1 | hall vert top
w([[4.5,8.9],[4.5,12.8]])                 # bed2|kitchen
w([[7.0,8.9],[7.0,12.8]])                 # kitchen|bath
# --- elevator hole ring ---
w([[19.25,15.76],[21.06,15.76],[21.06,17.57],[19.25,17.57],[19.25,15.76]], 0.16)

LABELS = [
 # U0
 {"at":[18,2],"type":"bedroom","unit":0},
 {"at":[21.7,2],"type":"bedroom","unit":0},
 {"at":[18.6,8],"type":"bedroom","unit":0},
 {"at":[27,9],"type":"bedroom","unit":0},
 {"at":[27,3.5],"type":"living","unit":0},
 {"at":[27,13.5],"type":"kitchen","unit":0},
 {"at":[21.7,7.2],"type":"bathroom","unit":0},
 {"at":[21.7,9.6],"type":"bathroom","unit":0},
 {"at":[18,13],"type":"storeroom","unit":0},
 {"at":[24.4,10],"type":"corridor","unit":0},
 {"at":[14,11.7],"type":"balcony","unit":0},
 # U1
 {"at":[12,26],"type":"living","unit":1},
 {"at":[18,25],"type":"kitchen","unit":1},
 {"at":[11.8,31.5],"type":"bedroom","unit":1},
 {"at":[14.7,31.5],"type":"bedroom","unit":1},
 {"at":[18,28.5],"type":"bedroom","unit":1},
 {"at":[18.5,32.3],"type":"bathroom","unit":1},
 {"at":[12.9,20.3],"type":"bathroom","unit":1},
 {"at":[15.8,20.3],"type":"storeroom","unit":1},
 {"at":[12,22.5],"type":"corridor","unit":1},
 # U2
 {"at":[33.5,17],"type":"living","unit":2},
 {"at":[32.4,23.5],"type":"bedroom","unit":2},
 {"at":[35.5,23.5],"type":"bedroom","unit":2},
 {"at":[27.8,23.3],"type":"kitchen","unit":2},
 {"at":[24.8,23],"type":"bedroom","unit":2},
 {"at":[27.8,20.2],"type":"bathroom","unit":2},
 {"at":[29.4,21],"type":"bathroom","unit":2},
 {"at":[25.6,19.8],"type":"storeroom","unit":2},
 {"at":[29.9,18.5],"type":"corridor","unit":2},
 # U3
 {"at":[2.5,18],"type":"living","unit":3},
 {"at":[7.5,19.5],"type":"bedroom","unit":3},
 {"at":[2.2,11],"type":"bedroom","unit":3},
 {"at":[5.7,11],"type":"kitchen","unit":3},
 {"at":[8.4,11.5],"type":"bathroom","unit":3},
 {"at":[6,15.8],"type":"storeroom","unit":3},
 {"at":[8.4,13.4],"type":"corridor","unit":3},
 # public
 {"at":[10.9,18],"type":"corridor"},
 {"at":[18.8,21.3],"type":"corridor"},
 {"at":[26,16.75],"type":"corridor"},
]

DOORS = [
 {"at":[24.0,16.0],"width":1.0,"kind":"entrance"},
 {"at":[18.8,22.1],"width":1.0,"kind":"entrance"},
 {"at":[28.9,16.75],"width":1.0,"kind":"entrance"},
 {"at":[9.88,16.0],"width":1.0,"kind":"entrance"},
 # U0
 {"at":[18.0,4.3],"width":0.85,"kind":"room"},
 {"at":[21.7,4.3],"width":0.85,"kind":"room"},
 {"at":[18.5,6.1],"width":0.85,"kind":"room"},
 {"at":[25.3,5.2],"width":0.85,"kind":"room"},
 {"at":[25.3,9.0],"width":0.85,"kind":"room"},
 {"at":[25.3,13.0],"width":0.85,"kind":"room"},
 {"at":[23.5,7.2],"width":0.85,"kind":"room"},
 {"at":[23.5,9.6],"width":0.85,"kind":"room"},
 {"at":[18.0,12.2],"width":0.85,"kind":"room"},
 {"at":[16.23,11.6],"width":0.85,"kind":"room"},
 # U1
 {"at":[10.5,23.5],"width":0.85,"kind":"room"},
 {"at":[18.0,23.5],"width":0.85,"kind":"room"},
 {"at":[13.0,21.64],"width":0.85,"kind":"room"},
 {"at":[15.8,21.64],"width":0.85,"kind":"room"},
 {"at":[11.8,28.73],"width":0.85,"kind":"room"},
 {"at":[14.7,28.73],"width":0.85,"kind":"room"},
 {"at":[16.19,27.8],"width":0.85,"kind":"room"},
 {"at":[18.0,31.0],"width":0.85,"kind":"room"},
 # U2
 {"at":[30.9,17.0],"width":0.85,"kind":"room"},
 {"at":[32.4,20.5],"width":0.85,"kind":"room"},
 {"at":[35.4,20.5],"width":0.85,"kind":"room"},
 {"at":[28.9,23.5],"width":0.85,"kind":"room"},
 {"at":[27.8,19.0],"width":0.85,"kind":"room"},
 {"at":[29.4,20.0],"width":0.85,"kind":"room"},
 {"at":[23.5,19.0],"width":0.85,"kind":"room"},
 {"at":[25.6,19.0],"width":0.85,"kind":"room"},
 {"at":[30.0,25.06],"width":0.85,"kind":"room"},
 # U3
 {"at":[2.5,14.0],"width":0.85,"kind":"room"},
 {"at":[2.5,12.8],"width":0.85,"kind":"room"},
 {"at":[5.7,12.8],"width":0.85,"kind":"room"},
 {"at":[8.4,12.8],"width":0.85,"kind":"room"},
 {"at":[8.4,17.6],"width":0.85,"kind":"room"},
 {"at":[7.0,15.8],"width":0.85,"kind":"room"},
]

if __name__ == "__main__":
    polys, inner, wu = spaces(FAC, W)
    tot = {}
    used = 0.0
    print("polygons:", len(polys))
    for lab in LABELS:
        pt = Point(lab["at"])
        hit = [p for p in polys if p.contains(pt)]
        if not hit:
            print("MISS", lab); continue
        p = max(hit, key=lambda q: q.area)
        u = lab.get("unit", "pub")
        key = (u, lab["type"])
        tot.setdefault(u, {}).setdefault(lab["type"], 0.0)
        tot[u][lab["type"]] += p.area
        used += p.area
        print(f"u{u} {lab['type']:9s} {p.area:7.2f}  {tuple(round(v,2) for v in p.bounds)}")
    print()
    for u, d in tot.items():
        net = sum(v for k, v in d.items() if k != "balcony")
        print("unit", u, {k: round(v,1) for k,v in d.items()}, "NET", round(net,1))
    cu = unary_union(CORES).area
    facade_area = OUT.area - inner.area
    print("coverage", round((used + wu.area + cu + facade_area)/OUT.area, 4))
    # unmatched polygons
    for p in polys:
        if not any(p.contains(Point(l["at"])) for l in LABELS):
            if p.area > 0.3:
                print("UNUSED", round(p.area,2), tuple(round(v,2) for v in p.bounds))
    out = {"facade": FAC, "walls": W, "labels": LABELS, "doors": DOORS}
    json.dump(out, open("/home/agent/work/layout.json","w"))
