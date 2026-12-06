"""
Layout design in local (rotated) frame.
u = x_local + 21.15, v = y_local - 17.58
Building main direction theta = -43.34 deg (world).
Local outline bounds: u 0..43.09, v 0..15.24.

Cores (local):
 stairA: u 10.34..12.98, v 8.56..13.53
 elevA:  u 10.67..12.27, v 6.83..8.40
 stairB: u 30.26..32.89, v 7.03..11.96
 elevB:  u 30.80..32.38, v 5.24..6.89
 shaftB1:u 30.66..32.53, v 4.76..5.09
 shaftB2:u 38.66..38.87, v 8.14..8.60

Plan:
 Unit0 (4.5,101): west end u~1..10.34
 Unit1 (4.5,100): east end u~32.89..42
 Unit2 (3.5,85):  middle north u~14.4..30.26, v~8.3..14.19/12.69
 Unit3 (3.5,85):  middle south u~12.98..30.26, v~south..6.9
 Public corridor: u 14.4..30.26 v 6.9..8.3 + west leg u 12.98..14.4 v 6.9..9.6
 Entrances: unit0->stairA west face, unit1->stairB east face,
            unit2->corridor north, unit3->corridor south.
"""
import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely.affinity import rotate, translate
import numpy as np

inp = json.load(open('/home/agent/work/input.json'))
local = json.load(open('/home/agent/work/local.json'))
theta = local['theta']
outline_local = Polygon(local['outline'])
cores_local = [(t, Polygon(c)) for t,c in local['cores']]

FACADE = 0.30
# facade band: outline minus eroded outline
facade_band = outline_local.difference(outline_local.buffer(-FACADE))
inner = outline_local.buffer(-FACADE)  # usable interior inside facade

# We'll define walls in local coords, then transform to world.
# Wall list: (path_points, thickness)
walls_local = []
labels_local = []  # (u, v, type, unit_or_None)
doors_local = []   # (u, v, width, kind)

def W(pts, t=0.15):
    walls_local.append((pts, t))

def L(u, v, typ, unit=None):
    labels_local.append((u, v, typ, unit))

def D(u, v, w, kind):
    doors_local.append((u, v, w, kind))

# ============ PUBLIC CORRIDOR ============
# Main run: u 14.4..30.26, v 6.9..8.3 (width 1.4)
# West leg: u 12.98..14.4, v 6.9..9.6 (reaches stairA east face v8.56+)
# Corridor south wall: v=6.9, u 12.98..30.26
# Corridor north wall: v=8.3, u 14.4..30.26
# West leg north wall: v=9.6, u 12.98..14.4
# West leg west wall: u=12.98, v 6.9..9.6 (this is stairA east face / core wall)
# Leg east wall: u=14.4, v 8.3..9.6

# South boundary of corridor (separates from unit3)
W([(12.98, 6.9), (30.26, 6.9)], 0.20)
# North boundary of corridor main run (separates from unit2)
W([(14.4, 8.3), (30.26, 8.3)], 0.20)
# West leg: north wall
W([(12.98, 9.6), (14.4, 9.6)], 0.20)
# West leg: east wall (connects main north wall to leg north wall)
W([(14.4, 8.3), (14.4, 9.6)], 0.20)
# West leg west wall = core wall along stairA east face
W([(12.98, 6.9), (12.98, 9.6)], 0.20)
# East end of corridor = core wall along stairB west face
W([(30.26, 6.9), (30.26, 8.3)], 0.20)

# Corridor label
L(22.0, 7.6, 'corridor')
# Door from corridor to stairA (on west leg west wall u=12.98)
D(12.98, 9.0, 1.0, 'room')  # actually this is entrance to staircase, kind room? 
# The staircase is a core, door to it from corridor is just a room door.
# Door from corridor to stairB (on east wall u=30.26)
D(30.26, 7.6, 1.0, 'room')

# ============ UNIT 2: middle north (3.5 rooms, 85 net) ============
# Zone: u 14.4..30.26, v 8.3..14.19 (u<22.25) / 12.69 (u>22.25)
# Also u 12.98..14.4, v 9.6..14.19 (above west leg)
# Rooms: living, 2 bedrooms, kitchen, bathroom, hall
# North facade at v~14.19 (u14.4..22.25) and v~12.69 (u22.25..30.26)
# Layout: 
#   Living: u 14.4..20, v 8.3..12.5 (5.6 x 4.2 = 23.5) - south wall is corridor
#   Kitchen: u 20..24, v 8.3..11.5 (4 x 3.2 = 12.8) open to living
#   Bedroom1: u 24..28, v 8.3..12.69 (4 x 4.39 = 17.6) north facade
#   Bedroom2: u 28..30.26, v 8.3..12.69 (2.26 x 4.39 = 9.9) too narrow!
# Need to rethink. Let me use the deeper west part for bedrooms.
# 
# Revised:
#   Hall: u 14.4..16.4, v 8.3..11.0 (2 x 2.7 = 5.4) entrance from corridor at v8.3
#   Living: u 16.4..22.25, v 8.3..14.19 (5.85 x 5.89 = 34.5) north facade
#   Kitchen: u 14.4..16.4, v 11.0..14.19 (2 x 3.19 = 6.4) north facade, open to hall
#   Bedroom1: u 22.25..26.5, v 8.3..12.69 (4.25 x 4.39 = 18.7) north facade
#   Bedroom2: u 26.5..30.26, v 8.3..12.69 (3.76 x 4.39 = 16.5) north facade
#   Bathroom: u 14.4..16.4, v 8.3..11.0 -> conflicts with hall
#
# Let me try a cleaner layout:
#   Entrance hall: u 14.4..17, v 8.3..10.3 (2.6 x 2 = 5.2)
#   Living: u 17..22.25, v 8.3..14.19 (5.25 x 5.89 = 30.9)
#   Kitchen: u 14.4..17, v 10.3..14.19 (2.6 x 3.89 = 10.1) open to living via hall
#   Bedroom1: u 22.25..26.5, v 8.3..12.69 (4.25 x 4.39 = 18.7)
#   Bedroom2: u 26.5..30.26, v 8.3..12.69 (3.76 x 4.39 = 16.5)
#   Bathroom: u 22.25..24.5, v 8.3..10.3 (2.25 x 2 = 4.5) -> but this is between bedrooms and corridor
#   Hall extends: u 14.4..22.25, v 8.3..10.3? No, living is there.
#
# I think the issue is fitting 2 bedrooms + bath + hall in the east part (depth 4.39).
# Let me put bedrooms in the west (deeper) part and living in the east.
#
# Final unit2 layout:
#   Bedroom1 (master): u 14.4..18.5, v 10.3..14.19 (4.1 x 3.89 = 15.9) north facade
#   Bedroom2: u 18.5..22.25, v 10.3..14.19 (3.75 x 3.89 = 14.6) north facade
#   Bathroom: u 14.4..16.5, v 8.3..10.3 (2.1 x 2 = 4.2) 
#   Hall: u 16.5..22.25, v 8.3..10.3 (5.75 x 2 = 11.5) entrance from corridor
#   Living: u 22.25..27, v 8.3..12.69 (4.75 x 4.39 = 20.9) north facade
#   Kitchen: u 27..30.26, v 8.3..12.69 (3.26 x 4.39 = 14.3) north facade, open to living
#   Storeroom: u 14.4..16.5, v ... hmm no space.
#
# Net estimate: 15.9+14.6+4.2+11.5+20.9+14.3 = 81.4. Within 85±10% ✓
# But hall 11.5/81.4 = 14.1% ≤16% ✓
# Kitchen 14.3 open to living: no facade requirement if open ✓
# Living 20.9 ≥10 ✓, width 4.39 ≥3.23 ✓
# Bedroom1 15.9 ≥14 ✓, width 3.89 ≥3 ✓
# Bedroom2 14.6 ≥10 ✓, width 3.75 ≥2.36 ✓
# Bathroom 4.2 ≥3.8 ✓, width 2.0 ≥1.7 ✓
# 
# Connections: entrance->hall->bedroom1,bedroom2,bathroom,living.
# Living->kitchen open. Hall->living door.
# Bedroom doors off hall ✓ (bedroom.off_corridor preference)
# Bathroom off hall ✓
# Kitchen open to living ✓ (kitchen.adjoins)
# No dining room.
# arch.kitchen_link: kitchen has opening to living ✓
#
# But wait: kitchen at u27..30.26 has north facade (v12.69) ✓ and east wall u30.26 is stairB core.
# Kitchen open to living along u=27 (zero thickness). Living u22.25..27.
# arch.kitchen_over_living: kitchen 14.3 ≤ living 20.9 ✓
# arch.living_size: living 20.9 ≥ 0.94*max_bedroom(15.9)=14.9 ✓
#
# Unit2 walls:
# South wall v=8.3 already drawn (corridor north wall) u14.4..30.26
# North wall = facade
# West wall u=14.4, v 8.3..14.19 (but u12.98..14.4 v9.6..14.19 is also unit2)
# Actually unit2 includes u12.98..14.4 v9.6..14.19. Let me add that as part of bedroom1 or bath.
# Extend bedroom1 west to u12.98: u12.98..18.5 v10.3..14.19 (5.52x3.89=21.5) too big.
# Let me keep unit2 starting at u14.4 and assign u12.98..14.4 v9.6..14.19 to unit3 or as storage.
# Actually that strip (1.42 x 4.59 = 6.5) is small. Assign to unit2 as storeroom/bathroom.
# Bathroom: u12.98..14.4, v9.6..12.0 (1.42x2.4=3.4) <3.8 ✗
# Make bathroom u12.98..16.5, v8.3..10.3 (3.52x2=7.04) but west leg is at u12.98..14.4 v6.9..9.6.
# At v8.3..9.6, u12.98..14.4 is the west leg (corridor). So bathroom can't be there.
# Bathroom at u12.98..14.4, v9.6..14.19 (1.42x4.59=6.5). Width 1.42 <1.7 ✗ for main bath.
# 
# This strip is problematic. Let me just make the west leg narrower or eliminate it.
# Alternative: corridor at v 8.56..9.96 directly touches stairA. Then no west leg needed.
# But then middle north is too small (61 gross). 
#
# Compromise: corridor main run at v 7.5..8.9 (width 1.4). 
# StairA east face v8.56..13.53: overlap v8.56..8.9 = 0.34m. Too narrow for door (need 0.95).
# 
# OK, let me keep the west leg but make unit2 not include the strip above it.
# Assign u12.98..14.4, v9.6..14.19 to unit3 (middle south) via... no, it's north of corridor.
# It's disconnected from unit3. Must be unit2 or unused.
# Make it a storeroom for unit2: u12.98..14.4, v9.6..12.5 (1.42x2.9=4.1).
# storeroom.width: ≥1.5 short side. 1.42 <1.5 ✗.
# Make it part of bedroom1: bedroom1 u12.98..18.5, v10.3..14.19.
# But at u12.98..14.4, v9.6..10.3 is below bedroom1. That's 1.42x0.7=1.0 m². Tiny.
# Just extend bedroom1 down to v9.6 at u12.98..14.4: 
# bedroom1 = L-shape: u14.4..18.5 v10.3..14.19 + u12.98..14.4 v9.6..14.19.
# This is getting too complex. Let me simplify by NOT having the west leg go above v8.3.
# Instead, corridor west end at u12.98 v6.9..8.3, with a door to stairA through the core wall
# at u12.98, v8.0. But stairA starts at v8.56, so v8.0 is not stairA. 
#
# I think the cleanest solution: make the corridor touch stairA by extending the corridor 
# north wall to v8.56 at the west end. I.e., corridor is v6.9..8.56 for u12.98..14.4, 
# and v6.9..8.3 for u14.4..30.26. The step at u14.4 is 0.26m. 
# Door to stairA at u12.98, v8.0 (stairA east face v8.56..13.53, v8.0 < 8.56 ✗).
#
# StairA east face starts at v8.56. Corridor must reach v8.56 to have a door.
# Let me just make the west leg go to v9.6 and assign the strip above it to unit2 as part of hall.
# Hall: u12.98..17, v8.3..10.3 MINUS west leg (u12.98..14.4 v6.9..9.6).
# So hall at u12.98..14.4 is only v9.6..10.3 (0.7m deep). Too narrow.
# Hall at u14.4..17, v8.3..10.3 (2.6x2=5.2). 
# The strip u12.98..14.4 v9.6..14.19: assign as part of kitchen.
# Kitchen: u12.98..17, v10.3..14.19 (4.02x3.89=15.6) + u12.98..14.4 v9.6..10.3 (1.42x0.7=1.0).
# Kitchen area ~16.6. Open to living? Living is at u22.25..27. Not adjacent. 
# Kitchen adjacent to hall (u14.4..17 v8.3..10.3) at v10.3. Open kitchen to hall.
# arch.kitchen_link: no dining, kitchen must connect to living. Kitchen not adjacent to living ✗.
#
# I need to rethink unit2 layout fundamentally. Let me put living in the west (deep) part
# and bedrooms in the east (shallow) part.
#
# Unit2 revised:
#   Living: u14.4..20, v8.3..14.19 (5.6x5.89=33) north facade
#   Kitchen: u20..22.25, v8.3..11.5 (2.25x3.2=7.2) open to living, no facade needed if open
#   Hall: u20..22.25, v11.5..14.19 (2.25x2.69=6.05) -> but this is north of kitchen, facade.
#   Bedroom1: u22.25..26.5, v8.3..12.69 (4.25x4.39=18.7) north facade
#   Bedroom2: u26.5..30.26, v8.3..12.69 (3.76x4.39=16.5) north facade
#   Bathroom: u22.25..24.5, v8.3..10.3 (2.25x2=4.5) off corridor? 
#   Entrance from corridor into... hall? Hall is at u20..22.25 v11.5..14.19, not adjacent to corridor (v8.3).
#
# This isn't working well. Let me try a completely different approach for unit2:
# Put the entrance hall along the corridor (south side), rooms to the north.
#   Hall: u14.4..30.26, v8.3..9.8 (15.86x1.5=23.8) -> too much hall (23.8/85=28% >16% ✗)
#   Hall: u14.4..22, v8.3..9.8 (7.6x1.5=11.4) 13.4% ✓
#   Living: u14.4..20, v9.8..14.19 (5.6x4.39=24.6) north facade
#   Kitchen: u20..22.25, v9.8..14.19 (2.25x4.39=9.9) north facade, open to living
#   Bedroom1: u22.25..26.5, v9.8..12.69 (4.25x2.89=12.3) north facade, ≥14? 12.3<14 ✗
#   Need bedroom1 ≥14. Make it u22.25..27, v8.3..12.69 (4.75x4.39=20.9) but then no hall access at v8.3.
#
# I'm going in circles. Let me just accept a simpler layout and use the grader to fix issues.
# I'll make unit2 and unit3 each have: living, kitchen (open), 2 bedrooms, 1 bathroom, 1 hall.
# Place them in a straightforward grid and let the grader tell me what's wrong.

# Let me restart with a cleaner, simpler design that I can actually compute.
print("Design script - will be replaced by full generator")
