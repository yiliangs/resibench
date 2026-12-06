import json, sys
from eval import evaluate

# tunables
FAC = 0.30
B   = float(sys.argv[1]) if len(sys.argv)>1 else 7.83
W2Y = float(sys.argv[2]) if len(sys.argv)>2 else 6.40
T_CORE = 0.16
T_DEM  = 0.20
T_PART = 0.12

def W(path, t): return {"path":[[round(x,2),round(y,2)] for x,y in path], "thickness":t}
def L(at, typ, unit=None):
    d={"at":[round(at[0],2),round(at[1],2)],"type":typ}
    if unit is not None: d["unit"]=unit
    return d
def D(at, w, kind): return {"at":[round(at[0],2),round(at[1],2)],"width":w,"kind":kind}

walls=[]; labels=[]; doors=[]

# ---- core surround ----
walls += [W([(7.83,0.20),(7.83,4.30)],T_CORE),   # core west
          W([(10.42,0.20),(10.42,4.30)],T_CORE),  # core east
          W([(7.75,0.52),(10.50,0.52)],T_CORE)]   # core south
# ---- public corridor: west leg + landing ----
walls += [W([(6.45,0.20),(6.45,7.36)],T_DEM),      # W1 west leg / unit0 lower east
          W([(6.45,W2Y),(10.42,W2Y)],T_DEM),      # W2 landing north
          W([(10.42,4.30),(10.42,10.90)],T_DEM)]  # W3 landing east / bed3 east
# ---- unit0 / unit1 boundary north ----
walls += [W([(B,W2Y),(B,10.90)],T_DEM)]           # W4

# ================= UNIT 0 =================
# bedrooms west block
walls += [W([(3.54,0.20),(3.54,7.36)],T_PART),    # bed east boundary
          W([(0.20,4.24),(3.54,4.24)],T_PART),    # bedA north / bedB south
          W([(0.20,7.36),(6.45,7.36)],T_PART)]    # bedB / hall / storage2 north
# hall passage + services east column
walls += [W([(4.56,0.20),(4.56,4.30)],T_PART),    # passage east / services west (lower)
          W([(4.56,2.34),(6.45,2.34)],T_PART),    # storage1 north
          W([(4.56,4.24),(6.45,4.24)],T_PART),    # bath north / hall south
          W([(4.56,6.46),(6.45,6.46)],T_PART),    # storage2 south
          W([(4.56,5.96),(4.56,7.36)],T_PART),    # storage2 west / hall passage north east
          W([(3.54,7.36),(4.56,7.36)],T_PART)]    # hall north at living
# kitchen open to living (zero line)
walls += [W([(6.20,7.30),(6.20,10.20)],0.0)]
labels += [L((1.8,2.2),"bedroom",0),   # bedA
           L((1.8,5.8),"bedroom",0),   # bedB
           L((4.0,5.0),"corridor",0),  # hall (passage + entry, one space)
           L((5.5,3.3),"bathroom",0),
           L((5.5,1.3),"storeroom",0),
           L((5.5,6.9),"storeroom",0),
           L((2.0,9.0),"living",0),
           L((7.0,9.0),"kitchen",0)]
doors += [D((6.45,5.0),1.0,"entrance"),
          D((3.54,3.0),0.85,"room"),   # bedA <- passage
          D((3.54,5.0),0.85,"room"),   # bedB <- hall
          D((4.56,1.3),0.8,"room"),    # storage1 <- passage
          D((5.3,4.24),0.8,"room"),    # bath <- hall
          D((5.5,6.46),0.8,"room"),    # storage2 <- hall
          D((4.0,7.36),0.9,"room")]    # hall <- living

# ================= UNIT 1 =================
walls += [W([(10.40,4.16),(17.96,4.16)],T_PART),  # bed1/bed2 north
          W([(13.86,0.20),(13.86,4.16)],T_PART),  # bed1 east / bed2 west
          W([(14.66,4.22),(14.66,5.96)],T_PART),  # hall east
          W([(16.86,4.22),(16.86,5.96)],T_PART),  # bath east
          W([(10.40,5.96),(17.96,5.96)],T_PART)]  # middle band north (hall/bath/storage -> living)
# kitchen open to living (zero lines)
walls += [W([(15.60,5.90),(15.60,8.80),(18.10,8.80)],0.0)]
labels += [L((12.0,2.0),"bedroom",1),   # bed1
           L((16.0,2.0),"bedroom",1),   # bed2
           L((9.2,8.5),"bedroom",1),    # bed3
           L((12.0,5.0),"corridor",1),  # hall
           L((15.7,5.0),"bathroom",1),
           L((17.4,5.0),"storeroom",1),
           L((13.0,8.5),"living",1),
           L((16.8,7.4),"kitchen",1)]
doors += [D((10.42,5.0),1.0,"entrance"),
          D((10.42,7.0),0.85,"room"),   # bed3 <- living
          D((12.0,5.96),0.9,"room"),    # hall <- living
          D((14.66,5.0),0.8,"room"),    # bath <- hall
          D((17.4,4.16),0.8,"room"),    # storage <- bed2
          D((12.0,4.16),0.85,"room"),   # bed1 <- hall
          D((14.2,4.16),0.85,"room")]   # bed2 <- hall

# public corridor label (landing)
labels += [L((9.1,5.3),"corridor")]

layout={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(layout, open("layout.json","w"), indent=1)
evaluate(layout)
