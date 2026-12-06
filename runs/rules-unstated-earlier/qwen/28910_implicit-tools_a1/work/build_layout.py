import json
from eval_layout import evaluate

def build(p):
    f = p["f"]
    xe = p["xe"]          # spine east wall x
    ys = p["ys"]          # spine south wall y
    ya = p["ya"]          # arm south wall y (west of stair)
    yn = p["yn"]          # arm north wall y
    yb = p["yb"]          # unit0/unit1 boundary east of spine
    walls = []
    def W(path, t):
        walls.append({"path": [[round(x,2), round(y,2)] for x,y in path], "thickness": t})
    # corridor spine west wall along core east edges
    W([[9.65,10.52],[9.70,7.81],[9.70,7.64],[9.72,6.21],[9.72,ys]], 0.2)
    W([[xe,ys],[xe,yn]], 0.2)                      # spine east
    W([[9.72,ys],[xe,ys]], 0.2)                    # spine south
    ynw = p["ynw"]                                  # arm north wall y (west of stair)
    W([[0.9,ynw],[7.6,ynw],[7.6,yn],[xe,yn]], 0.2)  # arm north (stepped)
    W([[0.9,ya],[7.60,ya],[7.59,10.48],[9.65,10.52]], 0.2)  # arm south (west part + stair top)
    W([[7.60,ya],[7.63,7.73]], 0.2)                # stair west below arm
    W([[7.63,7.73],[8.19,7.74],[8.24,7.77],[8.24,7.79],[9.70,7.81]], 0.2)  # stair south
    W([[7.63,7.73],[8.36,7.62]], 0.2)               # stair SW -> elevator NW
    W([[8.36,7.62],[9.70,7.64]], 0.25)              # elevator north
    W([[8.36,7.62],[8.38,6.18]], 0.2)               # elevator west
    W([[8.38,6.18],[9.72,6.21]], 0.2)               # elevator south
    W([[xe,yb],[15.7,yb]], 0.25)                    # unit0/unit1 east boundary
    # ---- unit 1 ----
    W([[4.4,0.0],[4.4,4.0]], 0.12)
    W([[8.0,0.0],[8.0,4.0]], 0.12)
    W([[0.9,4.0],[8.0,4.0]], 0.12)
    W([[8.0,4.0],[8.0,5.2]], 0.12)
    W([[0.9,5.2],[6.8,5.2]], 0.12)
    W([[4.4,5.2],[4.4,ya]], 0.12)                  # bed3 east wall (tall)
    W([[6.8,5.2],[6.8,7.6]], 0.12)                 # bath1 / hall north
    W([[8.0,5.2],[11.8,5.2]], 0.12)
    W([[11.8,5.2],[15.7,5.2]], 0.0)
    W([[11.8,5.2],[11.8,yb]], 0.12)
    W([[4.4,7.6],[7.63,7.6],[7.63,7.73]], 0.12)    # bath1+hall north / west-middle rooms
    W([[6.0,7.6],[6.0,ya]], 0.12)                  # bath2 / laundry
    # ---- unit 0 ----
    W([[12.15,8.0],[12.15,16.65]], 0.12)
    W([[11.1,8.0],[12.15,8.0]], 0.12)              # passage south / bedA notch
    W([[12.15,10.9],[15.7,10.9]], 0.12)
    W([[12.15,14.2],[15.7,14.2]], 0.12)
    W([[14.0,14.2],[14.0,16.65]], 0.12)
    W([[7.6,13.6],[12.15,13.6]], 0.12)             # hall / kitchen+dining
    W([[10.4,13.6],[10.4,16.65]], 0.0)             # kitchen / dining open
    W([[7.6,yn],[7.6,13.6]], 0.12)                 # living / hall
    W([[7.6,13.6],[7.6,16.65]], 0.0)               # living / kitchen open
    labels = [
        {"at":[4.0,10.6],"type":"corridor"},
        # unit 1
        {"at":[2.2,2.0],"type":"bedroom","unit":1},
        {"at":[6.2,2.0],"type":"bedroom","unit":1},
        {"at":[12.0,2.5],"type":"living","unit":1},
        {"at":[13.7,5.9],"type":"kitchen","unit":1},
        {"at":[7.4,6.4],"type":"corridor","unit":1},
        {"at":[2.6,7.0],"type":"bedroom","unit":1},
        {"at":[5.6,6.4],"type":"bathroom","unit":1},
        {"at":[5.2,8.4],"type":"bathroom","unit":1},
        {"at":[6.8,8.4],"type":"storeroom","unit":1},
        # unit 0
        {"at":[3.8,14.0],"type":"living","unit":0},
        {"at":[9.0,15.0],"type":"kitchen","unit":0},
        {"at":[11.3,15.0],"type":"dining","unit":0},
        {"at":[11.6,10.0],"type":"corridor","unit":0},
        {"at":[13.8,8.8],"type":"bedroom","unit":0},
        {"at":[13.8,12.5],"type":"bedroom","unit":0},
        {"at":[13.0,15.3],"type":"bathroom","unit":0},
        {"at":[14.8,15.3],"type":"storeroom","unit":0},
    ]
    doors = [
        {"at":[10.4,ys],"width":1.0,"kind":"entrance"},
        {"at":[10.4,yn],"width":1.0,"kind":"entrance"},
        {"at":[9.68,9.2],"width":0.95,"kind":"room"},
        {"at":[9.71,6.9],"width":0.9,"kind":"room"},
        # unit 1
        {"at":[2.3,4.0],"width":0.85,"kind":"room"},
        {"at":[6.2,4.0],"width":0.85,"kind":"room"},
        {"at":[2.3,5.2],"width":0.85,"kind":"room"},
        {"at":[4.4,8.4],"width":0.75,"kind":"room"},
        {"at":[5.8,5.2],"width":0.75,"kind":"room"},
        {"at":[7.0,7.6],"width":0.85,"kind":"room"},
        {"at":[9.5,5.2],"width":0.9,"kind":"room"},
        {"at":[11.8,5.9],"width":0.85,"kind":"room"},
        # unit 0
        {"at":[12.15,8.8],"width":0.85,"kind":"room"},
        {"at":[12.15,12.8],"width":0.85,"kind":"room"},
        {"at":[12.15,15.2],"width":0.75,"kind":"room"},
        {"at":[14.7,14.2],"width":0.75,"kind":"room"},
        {"at":[9.0,13.6],"width":0.85,"kind":"room"},
        {"at":[11.3,13.6],"width":0.85,"kind":"room"},
        {"at":[7.6,12.7],"width":0.9,"kind":"room"},
    ]
    return {"facade": f, "walls": walls, "labels": labels, "doors": doors}

P = dict(f=0.3, xe=11.1, ys=6.1, ya=9.0, yn=11.8, ynw=11.45, yb=6.8)

if __name__ == "__main__":
    layout = build(P)
    json.dump(layout, open("layout.json","w"), indent=1)
    evaluate(layout)
