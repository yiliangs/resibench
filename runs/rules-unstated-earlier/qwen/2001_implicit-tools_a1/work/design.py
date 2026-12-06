from check import report

# Plan D major boundaries (st coords). paths run into facade to ensure closure.
W = [
    ([[-2,10.5],[8.47,10.5]], 0.3),          # unit1 north west (covers shaft B)
    ([[8.47,10.5],[8.47,12.8]], 0.2),      # jog at stair west face
    ([[8.47,12.8],[17,12.8]], 0.2),       # unit1 north east (under stair)
    ([[6.81,10.5],[6.81,21.0]], 0.2),       # unit0 east
    ([[-2,21.0],[6.81,21.0]], 0.2),          # unit0 top
    ([[6.81,18.1],[17,18.1]], 0.2),         # landing north / unit2 south
    ([[8.47,16.99],[9.69,16.99]], 0.15),    # over stair west strip top
    ([[9.69,16.07],[13.02,16.07]], 0.15),   # stair main north face wall
    ([[8.47,13.57],[8.47,16.99]], 0.15),    # stair west face wall
    ([[13.02,13.57],[13.02,16.07]], 0.15),   # stair main east face wall
    # elevator enclosure (west face is unit0 east wall s6.81)
    ([[6.81,15.53],[8.3,15.53]], 0.15),     # elevator north
    ([[6.81,14.13],[8.3,14.13]], 0.15),     # elevator south
    ([[8.3,14.13],[8.3,15.53]], 0.15),      # elevator east
    ([[8.47,13.57],[13.02,13.57]], 0.15),   # stair south face wall
    ([[6.0,11.35],[7.2,11.35]], 0.3),       # shaft B enclosure
]

if __name__ == "__main__":
    report(W, 0.2)
