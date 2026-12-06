import json
from check import analyze

W = []
def w(path, t): W.append({"path": path, "thickness": t})

# demising / public corridor / core walls
w([[0,11.0],[10.0,11.0]], 0.2)            # unit0 south
w([[10.0,9.6],[10.0,16.92]], 0.2)         # unit0 east / cap east
w([[10.0,9.6],[16.64,9.6]], 0.15)         # unused block south / north strip north
w([[8.8,8.28],[8.8,11.0]], 0.15)          # cap west / north strip west
w([[6.1,8.28],[10.0,8.28]], 0.15)         # B hall north / kitchen south
w([[10.0,5.83],[10.0,8.28]], 0.15)        # spine west / B hall east (unit1 entrance)
w([[11.55,5.83],[11.55,8.28]], 0.15)      # core west / spine east
w([[10.0,5.83],[16.64,5.83]], 0.15)       # core south + spine south
w([[11.55,8.28],[14.66,8.28]], 0.15)      # core north (stair door)
w([[15.98,5.83],[15.98,7.62]], 0.15)      # core east
w([[14.66,7.62],[14.66,8.28]], 0.15)      # stair leg east / pocket west
w([[14.66,7.62],[15.98,7.62]], 0.12)      # elevator north / pocket south (lift door)

# unit0 internal
w([[5.25,12.25],[5.25,13.85]], 0.1)       # living | storeroom
w([[5.25,13.85],[5.25,16.62]], 0.0)       # living | kitchen (open)
w([[5.25,12.25],[7.95,12.25]], 0.1)       # livingL | storeroom
w([[5.25,13.85],[9.9,13.85]], 0.1)        # storeroom/kitchen | hall/bath
w([[7.95,11.0],[7.95,16.62]], 0.1)        # hall west
w([[0.0,16.62],[7.8,16.62]], 0.1)         # bedrooms south
w([[3.75,16.62],[3.75,20.22]], 0.1)       # bed1 | bed2

# unit1 internal
t1 = 0.18
w([[6.05,5.83],[6.05,8.28]], t1)         # living east (hall)
w([[6.05,8.28],[6.05,11.0]], 0.0)         # living | kitchen (open)
w([[0.0,5.83],[6.05,5.83]], t1)          # living south (bed1/bed2 north)
w([[3.65,0.0],[3.65,5.83]], t1)          # bed1 | bed2
w([[6.05,0.0],[6.05,5.83]], t1)          # bed2 | bed3 / hall
w([[6.1,4.6],[10.0,4.6]], t1)            # bed3 north / B hall south
w([[10.45,0.0],[10.45,4.6]], t1)         # bed3 | bed4
w([[10.0,4.6],[16.64,4.6]], t1)          # hall row south (bed4/baths north)
w([[15.15,0.0],[15.15,4.6]], t1)         # bath1 | bath2
w([[13.85,0.0],[13.85,4.6]], t1)         # bed4 | baths
w([[8.0,7.0],[10.0,7.0]], t1)            # storeroom south
w([[8.0,7.0],[8.0,8.28]], t1)            # storeroom west

labels = [
 {"at":[2.5,13.5],"type":"living","unit":0},
 {"at":[6.5,15.2],"type":"kitchen","unit":0},
 {"at":[6.5,13.0],"type":"storeroom","unit":0},
 {"at":[8.9,12.0],"type":"corridor","unit":0},
 {"at":[8.9,15.2],"type":"bathroom","unit":0},
 {"at":[2.0,18.2],"type":"bedroom","unit":0},
 {"at":[5.5,18.2],"type":"bedroom","unit":0},
 {"at":[3.0,8.5],"type":"living","unit":1},
 {"at":[7.3,9.6],"type":"kitchen","unit":1},
 {"at":[8.0,6.0],"type":"corridor","unit":1},
 {"at":[1.8,2.5],"type":"bedroom","unit":1},
 {"at":[4.8,2.5],"type":"bedroom","unit":1},
 {"at":[8.0,2.0],"type":"bedroom","unit":1},
 {"at":[12.0,2.0],"type":"bedroom","unit":1},
 {"at":[14.5,2.0],"type":"bathroom","unit":1},
 {"at":[15.75,2.0],"type":"bathroom","unit":1},
 {"at":[9.0,7.6],"type":"storeroom","unit":1},
 {"at":[12.5,9.0],"type":"corridor"},
]

doors = [
 {"at":[9.0,11.0],"width":1.0,"kind":"entrance"},
 {"at":[10.0,6.4],"width":1.0,"kind":"entrance"},
 {"at":[14.1,8.28],"width":1.0,"kind":"room"},
 {"at":[15.3,7.62],"width":0.9,"kind":"room"},
 {"at":[7.95,11.6],"width":0.8,"kind":"room"},
 {"at":[7.95,13.0],"width":0.7,"kind":"room"},
 {"at":[8.9,13.85],"width":0.7,"kind":"room"},
 {"at":[2.0,16.62],"width":0.8,"kind":"room"},
 {"at":[4.5,16.62],"width":0.8,"kind":"room"},
 {"at":[6.05,6.5],"width":0.8,"kind":"room"},
 {"at":[7.0,8.28],"width":0.8,"kind":"room"},
 {"at":[2.0,5.83],"width":0.8,"kind":"room"},
 {"at":[4.5,5.83],"width":0.8,"kind":"room"},
 {"at":[8.0,4.6],"width":0.8,"kind":"room"},
 {"at":[12.0,4.6],"width":0.8,"kind":"room"},
 {"at":[14.5,4.6],"width":0.7,"kind":"room"},
 {"at":[15.75,4.6],"width":0.7,"kind":"room"},
 {"at":[8.0,7.6],"width":0.7,"kind":"room"},
]

layout = {"facade":0.3, "walls":W, "labels":labels, "doors":doors}
json.dump(layout, open("layout.json","w"), indent=1)
analyze(layout)
