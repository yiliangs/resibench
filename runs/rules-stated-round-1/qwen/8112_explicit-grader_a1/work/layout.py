import build as B
from build import wall, label, door

C1W, C1E = 13.8233, 16.0598
C2W, C2E = 32.5474, 34.8334
C1T, C2T = -1.8382, -1.7977
wC1E, wC1W = C1E+0.075, C1W-0.075
wC2W, wC2E = C2W-0.075, C2E+0.075
wC1T, wC2T = C1T+0.075, C2T+0.075
YW = 1.15; YE = 1.0; XM = 24.3; CT = 0.5; CB = -1.84
A_W = 6.14; A_E = 42.43; B_S = -7.3
T = 0.15; t = 0.10
DIV = 24.2
MID = (CB+CT)/2

# ================= public corridor =================
wall([(wC1E, CB),(wC2W, CB)], T)
wall([(wC1E, CT),(wC2W, CT)], T)
wall([(wC1E, CB),(wC1E, CT)], T)
wall([(wC2W, CB),(wC2W, CT)], T)
label((24.0, MID), "corridor")
door((wC1E, MID), 0.95, "room")
door((wC2W, MID), 0.95, "room")

# ================= U5 SML idx5 (44) =================
wall([(wC1E, B_S),(wC1E, CB)], T)
wall([(DIV, B_S),(DIV, CB)], T)
label((18.5, -5.5), "living", 5)
label((22.5, -5.5), "bedroom", 5)
label((17.8, -2.8), "kitchen", 5)
label((20.7, -2.8), "corridor", 5)
label((23.1, -2.8), "bathroom", 5)
wall([(wC1E, -3.8),(DIV, -3.8)], 0.08)
wall([(20.8, B_S),(20.8, -3.8)], 0.08)
wall([(19.5, -3.8),(19.5, CB)], 0.08)
wall([(22.0, -3.8),(22.0, CB)], 0.08)
door((wC1E, -5.0), 0.95, "entrance")
door((20.2, -3.8), 0.8, "room")
door((21.4, -3.8), 0.8, "room")
door((19.5, -2.8), 0.8, "room")
door((22.0, -2.8), 0.8, "room")

# ================= U1 SMR idx1 (45) =================
wall([(wC2W, B_S),(wC2W, CB)], T)
label((30.7, -5.5), "living", 1)
label((26.6, -5.5), "bedroom", 1)
label((25.8, -2.8), "kitchen", 1)
label((28.7, -2.8), "corridor", 1)
label((31.2, -2.8), "bathroom", 1)
wall([(DIV, -3.8),(wC2W, -3.8)], 0.08)
wall([(29.0, B_S),(29.0, -3.8)], 0.08)
wall([(27.5, -3.8),(27.5, CB)], 0.08)
wall([(30.0, -3.8),(30.0, CB)], 0.08)
door((wC2W, -5.0), 0.95, "entrance")
door((29.5, -3.8), 0.8, "room")
door((28.3, -3.8), 0.8, "room")
door((27.5, -2.8), 0.8, "room")
door((30.0, -2.8), 0.8, "room")

# ================= U0 west wrap idx0 (54) =================
wall([(A_W, YW),(wC1W, YW)], T)
wall([(wC1W, B_S),(wC1W, YW)], T)
wall([(C1W, wC1T),(C1E, wC1T)], T)
label((11.7, -4.5), "living", 0)
label((8.0, -4.8), "bedroom", 0)
label((8.0, -0.8), "kitchen", 0)
label((12.7, -0.5), "bathroom", 0)
label((10.6, -0.5), "corridor", 0)
wall([(9.6, B_S),(9.6, -2.6)], t)
wall([(9.6, -2.6),(9.6, YW)], t)
wall([(A_W, -2.6),(9.6, -2.6)], t)
wall([(9.6, -2.0),(wC1W, -2.0)], t)
wall([(11.6, -2.0),(11.6, YW)], t)
door((wC1W, -4.0), 0.95, "entrance")
door((9.6, -4.8), 0.8, "room")
door((10.6, -2.0), 0.8, "room")
door((9.6, -0.5), 0.8, "room")
door((11.6, -0.5), 0.8, "room")

# ================= U4 east wrap idx4 (53) =================
wall([(wC2E, YE),(A_E, YE)], T)
wall([(wC2E, B_S),(wC2E, YE)], T)
wall([(C2W, wC2T),(C2E, wC2T)], T)
label((36.9, -4.5), "living", 4)
label((40.6, -4.8), "bedroom", 4)
label((40.6, -0.8), "kitchen", 4)
label((35.9, -0.5), "bathroom", 4)
label((38.0, -0.5), "corridor", 4)
wall([(39.0, B_S),(39.0, -2.6)], t)
wall([(39.0, -2.6),(39.0, YE)], t)
wall([(39.0, -2.6),(A_E, -2.6)], t)
wall([(wC2E, -2.0),(39.0, -2.0)], t)
wall([(37.0, -2.0),(37.0, YE)], t)
door((wC2E, -4.0), 0.95, "entrance")
door((39.0, -4.8), 0.8, "room")
door((38.0, -2.0), 0.8, "room")
door((39.0, -0.5), 0.8, "room")
door((37.0, -0.5), 0.8, "room")

# ================= U2 NW idx2 (53) =================
wall([(XM, CT),(XM, 5.2)], T)
label((15.0, 1.5), "corridor", 2)     # S1 + MN hall
label((21.5, 2.5), "living", 2)
label((8.1, 3.3), "bedroom", 2)
label((11.9, 3.3), "kitchen", 2)
label((17.2, 1.2), "bathroom", 2)     # MN-left bath
wall([(A_W, 1.6),(C1W, 1.6)], t)
wall([(10.0, 1.6),(10.0, 5.2)], t)
wall([(C1W, 1.6),(C1W, 3.05)], t)
wall([(16.5, 2.0),(18.0, 2.0)], t)    # bath / MN hall
wall([(16.5, 0.5),(16.5, 2.0)], t)    # bath west
wall([(18.0, 0.5),(18.0, 3.05)], t)   # hall / living
door((14.9, wC1T), 0.95, "entrance")  # onto stair1 north face
door((6.8, 1.6), 0.8, "room")
door((10.5, 1.6), 0.8, "room")
door((17.0, 2.0), 0.8, "room")        # bath-hall
door((18.0, 2.5), 0.8, "room")        # living-hall

# ================= U3 NE idx3 (54) =================
label((33.0, 1.5), "corridor", 3)     # S2 + MN hall
label((27.0, 2.5), "living", 3)
label((40.4, 3.3), "bedroom", 3)
label((36.5, 3.3), "kitchen", 3)
label((30.2, 1.2), "bathroom", 3)
wall([(C2E, 1.6),(A_E, 1.6)], t)
wall([(38.5, 1.6),(38.5, 5.2)], t)
wall([(C2E, 1.6),(C2E, 3.14)], t)
wall([(29.5, 2.0),(31.0, 2.0)], t)
wall([(31.0, 0.5),(31.0, 2.0)], t)
wall([(29.5, 0.5),(29.5, 3.14)], t)
door((33.7, wC2T), 0.95, "entrance")  # onto stair2 north face
door((41.7, 1.6), 0.8, "room")
door((38.0, 1.6), 0.8, "room")
door((30.5, 2.0), 0.8, "room")
door((29.5, 2.5), 0.8, "room")

# leave deep end tabs unused
wall([(A_W, -7.3),(10.3, -7.3)], T)
wall([(38.3, -7.3),(A_E, -7.3)], T)

B.report()
B.emit("/home/agent/work/layout.json")
