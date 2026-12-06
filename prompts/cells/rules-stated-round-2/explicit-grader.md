# Task: lay out a residential floor

You are given one floor of a multi-unit residential building in the canton of Zurich, Switzerland: its outline, its vertical cores (staircases, lifts, shafts), the number of apartments (units) and, for each unit, its size in the Swiss room convention and its target net floor area. Lay out the whole floor: every room of every unit, the public corridor or corridors, and every door. The floor must be one that would be approved for a building permit in the canton of Zurich. 

## Input

All coordinates are in metres, in a plane with x to the right and y up. The bounding box of the outline starts at (0, 0).

- `outline`: the outer face of the floor's exterior walls, a closed polygon given as a list of [x, y] vertices (the closing vertex is not repeated). `plate_area` is its area in m².
- `cores`: fixed polygons you must keep clear and must not change. `type` is `staircase`, `elevator` (a lift) or `shaft`. A polygon is a list of [x, y] vertices, or an object `{"exterior": [...], "holes": [[...], ...]}`.
- `units`: the number of units.
- `programme`: for each unit (`unit_index` from 0), `rooms`, its size in the Swiss room convention (every bedroom and every living room counts one room, the kitchen adds a half, so a 3.5-room unit has a living room, two bedrooms and a kitchen), and `net_area`, its target net floor area in m² (the floor area of its rooms, balconies excluded).

```json
{{INSTANCE_JSON}}
```

## Output: draw the floor with walls

Answer with one JSON object and nothing else: no prose, no explanation, no Markdown fence. You draw walls, name the spaces they enclose and place the doors; a converter turns this into room polygons. Use this shape:

```
{
  "facade": 0.3,
  "walls": [{"path": [[x, y], [x, y], ...], "thickness": 0.15}, ...],
  "labels": [{"at": [x, y], "type": "living", "unit": 0}, {"at": [x, y], "type": "corridor"}, ...],
  "doors": [{"at": [x, y], "width": 0.95, "kind": "entrance"}, ...]
}
```

- `facade`: the thickness of the exterior walls, in metres. They are drawn for you as a band of this thickness just inside the outline.
- `walls`: every other wall on the floor, load-bearing or not. A wall is drawn centred on its `path` (two or more points; several points make a wall with bends; a path that ends at its first point is a closed ring) with its `thickness`. A wall may end anywhere inside another wall or the facade band: draw it to that wall's centreline; a wall that stops short leaves a gap. Two walls that end at the same point are joined at the corner. A wall with `thickness` 0 separates two spaces without any wall between them (an open plan: two rooms of one unit that touch). A core polygon is the clear inside of the core. It is already in the drawing as a solid with no wall around it, so a room drawn up to it touches it with no wall between, which the demising rule fails. Wherever a unit meets a core, draw the wall between them, at the position and thickness you choose.
- Areas are measured between wall faces. Each wall takes half its thickness from the spaces on either side, and the facade band takes its whole thickness from the spaces along it, so a unit's net area is smaller than the area inside its wall centrelines.
- `labels`: one point inside each space the walls enclose, with its type. A label must lie clear of every wall: a point inside a wall's or the facade's band labels nothing. Room types are `living`, `kitchen`, `dining`, `bedroom`, `bathroom`, `corridor` (a hall or passage inside the unit), `storeroom` and `balcony`; each needs its `unit`. A public corridor, outside every unit, is `corridor` with no `unit`. A space with no label is left out of the floor: it is unused floor.
- `doors`: every door on the floor. `at` is a point in the wall the door sits in (on its centreline is safest), `width` the width of the opening in metres, and `kind` is `entrance` for the door from a unit to the public corridor or a staircase, and `room` for every other door. The door is drawn along that wall, through its whole thickness.

Example, a small plate that is not one of the benchmark floors: a 14 x 9 m outline with one 2.5-room unit of 93 m² beside a public corridor along the east side. The facade is 0.2 m. The wall at x = 11.5 separates the unit from the corridor. A 0.2 m wall from (6, 0) to (6, 9) splits the unit: west of it, a wall at y = 4.5 gives the living room and the bedroom, each labelled; east of it, walls at y = 5.5 and x = 9 give the bathroom and the storeroom, and a zero-thickness line at y = 3.5 separates the hall from the kitchen, which stays open to it. The living room and the bedroom reach the hall through doors in the wall at x = 6. The six spaces measure 24.2, 24.2, 17.5, 10.3, 9.2 and 7.6 m², 92.9 m² in all.

```
{"facade": 0.2,
 "walls": [{"path": [[6, 0], [6, 9]], "thickness": 0.2},
           {"path": [[11.5, 0], [11.5, 9]], "thickness": 0.2},
           {"path": [[0, 4.5], [6, 4.5]], "thickness": 0.12},
           {"path": [[6, 5.5], [11.5, 5.5]], "thickness": 0.12},
           {"path": [[9, 5.5], [9, 9]], "thickness": 0.12},
           {"path": [[6, 3.5], [11.5, 3.5]], "thickness": 0}],
 "labels": [{"at": [3, 2.3], "type": "living", "unit": 0},
            {"at": [3, 6.7], "type": "bedroom", "unit": 0},
            {"at": [8.7, 1.8], "type": "kitchen", "unit": 0},
            {"at": [8.7, 4.5], "type": "corridor", "unit": 0},
            {"at": [7.5, 7.2], "type": "bathroom", "unit": 0},
            {"at": [10.2, 7.2], "type": "storeroom", "unit": 0},
            {"at": [12.7, 4.5], "type": "corridor"}],
 "doors": [{"at": [11.5, 4.5], "width": 1.0, "kind": "entrance"},
           {"at": [6, 4.0], "width": 0.8, "kind": "room"},
           {"at": [6, 5.0], "width": 0.8, "kind": "room"},
           {"at": [7.5, 5.5], "width": 0.8, "kind": "room"},
           {"at": [10.2, 5.5], "width": 0.8, "kind": "room"}]}
```

Use at most two decimals for coordinates.


## Rules

The floor is graded by the statements below. Each is a rule or a preference. A plan that breaks a rule fails the verdict of the rule's source; a preference is scored and never fails a plan, and a preference marked reported is measured and shown, not scored. Each statement ends with its source in brackets, and each source has its own verdict: [law], the planning and building law of the place and the task's programme; [practice], built practice, limits measured on built Zurich apartment plans; [standard], published standards beyond the local law; [architects], rules set by the licensed architects who reviewed the plans. The grader names every statement by the id before it.

### Floor rules

- `geometry admission` (rule): Geometry: rooms, corridors are valid, non-overlapping polygons inside the outline and outside every core polygon. [law]
- `wall thickness` (rule): Wall thickness: no wall and no facade is thicker than 0.45 m. [law]
- `tiling` (rule): Tiling: the rooms, corridors, cores, doors and walls cover at least 95 per cent of the outline. Floor that no label claims and no wall fills is unused, and so is wall drawn side by side or overlapping into a slab well over 0.45 m thick. [law]
- `demising` (rule): Demising: different units never touch, and no unit touches a corridor or core without a wall between them. Every unit is one connected region through its doors and open connections. [law]
- `unit access` (rule): Unit access: every unit has exactly one entrance door, onto a public corridor or directly onto a staircase. [law]
- `entrance door width` (rule): Entrance doors: at least 0.90 m clear width (VKF 16-15, 2.4.5). Clear width is the opening width less 0.05 m for the frame, so the opening is at least 0.95 m. [law]
- `room door width` (rule): Room doors: at least 0.80 m clear width (SIA 500), required only on floors with more than 8 units. [law]
- `corridor width` (rule): Corridor width: the escape route from every entrance door to a staircase is at least 1.20 m wide along the corridors (VKF 16-15, 2.4.5): a 1.20 m disc can travel through the corridors from the door to the staircase. Doors and lifts on the route do not count toward this width. [law]
- `escape length` (rule): Escape length: from every indoor point of a unit (balconies excluded), walking through the unit's doors, the entrance door and the corridors (lifts may be crossed), the route to the nearest staircase is at most 35 m when one staircase is reachable and at most 50 m when two or more are (VKF 16-15, 2.4.3). [law]
- `exit count` (rule): Exit count: a floor of up to 900 m² needs one vertical escape route, a larger floor two (VKF 16-15, 2.4.2); every unit must reach that many staircases. [law]

### Table 1: rooms

Each statement applies to every room of its row's type unless it says otherwise. The grid names the statements of each room type and attribute; the list below it gives them.

| Room | Size | Width | Proportion | Shape | Daylight and facade |
|---|---|---|---|---|---|
| living | `living.size` | `living.width`, `living.width.pref`, `living.width.built` | `living.proportion` | `living.shape` | `living.facade`, `living.facade.reach` |
| kitchen | `kitchen.size` | `kitchen.width` | `kitchen.proportion` | `kitchen.shape` | `kitchen.facade` |
| dining | `dining.size` | `dining.width` | `dining.proportion` | `dining.shape` | `dining.facade` |
| bedroom | `bedroom.size`, `bedroom.first` | `bedroom.first`, `bedroom.width`, `bedroom.width.pref` | `bedroom.proportion` | `bedroom.shape` | `bedroom.facade`, `bedroom.facade.reach` |
| bathroom | `bathroom.main`, `bathroom.second` | `bathroom.main`, `bathroom.second` | `bathroom.proportion` | `bathroom.shape` | `bathroom.facade` |
| corridor | `corridor.size` | `corridor.width`, `corridor.width.pref`, `corridor.turning`, `corridor.overwidth` | `corridor.proportion` | `corridor.ends` | `corridor.facade` |
| storeroom | `storeroom.size` | `storeroom.width` | `storeroom.proportion` | `storeroom.shape` | `storeroom.facade` |
| balcony | `balcony.size` | `balcony.present` | `balcony.proportion` | `balcony.shape` | `balcony.facade` |

living:

- `living.size` (rule): Every living room is at least 10 m2. [law: Zurich PBG s.303(1)]
- `living.width` (rule): No horizontal dimension of a living room is under 2.13 m: the short side of the smallest rectangle around it, at any rotation, is at least 2.13 m. [standard: IRC 2021 R304.2]
- `living.width.pref` (preference): At least one living room or bedroom of the unit is at least 3.50 m wide on the short side of its smallest enclosing rectangle. [standard: WBS 2015 criterion K15]
- `living.width.built` (rule): In a unit with a bedroom, every living room is at least 3.23 m on the short side of its smallest enclosing rectangle. [practice: built Zurich plans, the value 2 in 100 built units break]
- `living.proportion` (rule): In every living room the short side of the smallest rectangle around it, at any rotation, is at least 0.37 of its long side. [practice: built Zurich plans, the value 2 in 100 built units break]
- `living.shape` (rule): No living room has an interior angle under 45 degrees, and in a unit with a bedroom a 1.5 m disc that moves in the living room covers at least 0.89 of its area. [practice: built Zurich plans, the value 2 in 100 built units break]
- `living.facade` (rule): Every living room has at least 1.0 m of exterior wall or faces a balcony of its own unit, and its facade length times a glazing height of 1.4 m is at least one tenth of its floor area. [law: Zurich PBG s.302]
- `living.facade.reach` (rule): At least half of the floor area of every living room lies within 6 m of its facade and in a straight line of sight to it inside the room. [practice: built Zurich plans]

kitchen:

- `kitchen.size` (rule): A kitchen enclosed by walls (not open to a living or dining room) is at least 6 m2 in a unit with a bedroom, and at least 4 m2 in a unit with no bedroom. [law: Zurich BBV I s.36]
- `kitchen.width` (rule): A kitchen enclosed by walls (not open to a living or dining room) is at least 1.80 m on the short side of its smallest enclosing rectangle: a 0.60 m counter and 1.20 m of operating depth. [standard: WBS 2015, basic requirements; SIA 500:2009, secondary excerpt; International Property Maintenance Code 2021 404.2]
- `kitchen.proportion` (no requirement): No requirement for the proportion of a kitchen: no published source states one. [no source]
- `kitchen.shape` (rule): Every kitchen fills at least 0.759 of its smallest enclosing rectangle and has no interior angle under 45 degrees. [practice: built Zurich plans, the value 2 in 100 built units break]
- `kitchen.facade` (rule): In a unit of 3 or more rooms, a kitchen enclosed by walls has a window wall and glazing as a living room has: at least 1.0 m of exterior wall or a balcony of its own unit, and a facade length times a glazing height of 1.4 m of at least one tenth of its floor area. [law: Zurich BBV I s.36]

dining:

- `dining.size` (no requirement): No requirement for the size of a dining room: 432 built dining rooms are too few to set a limit, and no published source states one. [no source]
- `dining.width` (rule): No horizontal dimension of a dining room is under 2.13 m: the short side of the smallest rectangle around it, at any rotation, is at least 2.13 m. [standard: IRC 2021 R304.2]
- `dining.proportion` (no requirement): No requirement for the proportion of a dining room. [no source]
- `dining.shape` (no requirement): No requirement for the shape of a dining room. [no source]
- `dining.facade` (no requirement): No requirement for the daylight and facade of a dining room. [no source]

bedroom:

- `bedroom.size` (rule): Every bedroom is at least 10 m2. [law: Zurich PBG s.303(1)]
- `bedroom.first` (rule): At least one bedroom of the unit is at least 14 m2 and at least 3.00 m on the short side of its smallest enclosing rectangle. [standard: WBS 2015, basic requirements; SIA 500:2009, secondary excerpt]
- `bedroom.width` (rule): Every bedroom is at least 2.36 m on the short side of its smallest enclosing rectangle. [practice: built Zurich plans, the value 2 in 100 built units break]
- `bedroom.width.pref` (preference): Every bedroom and living room is at least 3.00 m wide on the short side of its smallest enclosing rectangle. [standard: WBS 2015 criterion K17]
- `bedroom.proportion` (rule): In every bedroom the short side of the smallest rectangle around it, at any rotation, is at least 0.48 of its long side. [practice: built Zurich plans, the value 2 in 100 built units break]
- `bedroom.shape` (rule): No bedroom has an interior angle under 45 degrees; every bedroom fills at least 0.75 of its smallest enclosing rectangle, and a 1.5 m disc that moves in it covers at least 0.87 of its area. [practice: built Zurich plans, the value 2 in 100 built units break]
- `bedroom.facade` (rule): Every bedroom has at least 1.0 m of exterior wall or faces a balcony of its own unit, and its facade length times a glazing height of 1.4 m is at least one tenth of its floor area. [law: Zurich PBG s.302]
- `bedroom.facade.reach` (rule): At least half of the floor area of every bedroom lies within 6 m of its facade and in a straight line of sight to it inside the room. [practice: built Zurich plans]

bathroom:

- `bathroom.main` (rule): The largest bathroom of the unit, its main sanitary room, is at least 3.8 m2 and at least 1.70 m on the short side of its smallest enclosing rectangle. [standard: WBS 2015, basic requirements; SIA 500:2009, secondary excerpt]
- `bathroom.second` (rule): Every other bathroom or WC of the unit is at least 2 m2 and at least 1.20 m on the short side of its smallest enclosing rectangle. [standard: WBS 2015, basic requirements; SIA 500:2009, secondary excerpt]
- `bathroom.proportion` (rule): In the largest bathroom of the unit the short side of the smallest rectangle around it, at any rotation, is at least 0.42 of its long side. [practice: built Zurich plans, the value 2 in 100 built units break]
- `bathroom.shape` (rule): The largest bathroom of the unit fills at least 0.76 of its smallest enclosing rectangle. [practice: built Zurich plans, the value 2 in 100 built units break]
- `bathroom.facade` (no requirement): No requirement for the daylight and facade of a bathroom: no published source states one. [no source]

corridor:

- `corridor.size` (rule): The corridors inside a unit together take at most 24 per cent of its net area, the area of its rooms other than balconies. [practice: built Zurich plans, the value 2 in 100 built units break]
- `corridor.width` (rule): A disc of 0.90 m diameter can travel in every corridor inside a unit between all its doors and open connections. [standard: WBS 2015, basic requirements; International Residential Code 2021 R311.6]
- `corridor.width.pref` (preference): A disc of 1.20 m diameter can travel in every corridor inside a unit between all its doors and open connections. [standard: Zurich PBG s.305(1); SIA 500:2009, secondary excerpt]
- `corridor.turning` (preference): A clear square of 1.20 m by 1.20 m lies before the unit's entrance door and before every door between two rooms of the unit, inside the room the door is entered from. [standard: WBS 2015, basic requirements]
- `corridor.overwidth` (rule): In every unit the corridor area farther than 0.75 m from the corridor's centre line is at most 7.9 m2. [practice: built Zurich plans, the value 2 in 100 built units break]
- `corridor.proportion` (no requirement): No requirement for the proportion of a corridor. [no source]
- `corridor.ends` (rule): In every corridor inside a unit, measured along the corridor's centre line, each end lies at most 4.31 m beyond the second door or open connection counted from that end. [practice: built Zurich plans, the value 2 in 100 built units break]
- `corridor.facade` (no requirement): No requirement for the daylight and facade of a corridor. [no source]

storeroom:

- `storeroom.size` (rule): The largest storeroom of a unit has at most 0.46 of the floor area of the unit's smallest bedroom. [practice: built Zurich plans, the value 2 in 100 built units break]
- `storeroom.width` (rule): A storeroom that a person enters is at least 1.50 m on the short side of its smallest enclosing rectangle: 0.60 m of shelf and 0.90 m of operating depth. A cupboard at most 0.80 m deep that opens to one room along at least half its long side is not a storeroom. [standard: WBS 2015, basic requirements]
- `storeroom.proportion` (rule): In every storeroom of 1.0 m2 or more the short side of the smallest rectangle around it, at any rotation, is at least 0.32 of its long side. [practice: built Zurich plans, the value 2 in 100 built units break]
- `storeroom.shape` (no requirement): No requirement for the shape of a storeroom. [no source]
- `storeroom.facade` (no requirement): No requirement for the daylight and facade of a storeroom: only a design book states one. [no source]

balcony:

- `balcony.size` (no requirement): No requirement for the size of a balcony. [no source]
- `balcony.present` (preference): The unit has a balcony, a private outdoor area at least 1.40 m deep on the short side of its smallest enclosing rectangle, reached directly from a room of the unit. [standard: WBS 2015, basic requirements]
- `balcony.proportion` (no requirement): No requirement for the proportion of a balcony. [no source]
- `balcony.shape` (no requirement): No requirement for the shape of a balcony. [no source]
- `balcony.facade` (no requirement): No requirement for the daylight and facade of a balcony. [no source]

### Table 2: connections

A connection is a door, or an open boundary of at least 0.80 m with no wall between two rooms of a unit; rooms that touch at a corner are not connected. The entrance row reads the room the unit's entrance door opens into.
R required, A allowed, O own (the column room is reached through the row room alone), F forbidden; a lower-case letter is a preference; a blank has no statement of its own.

| | living | kitchen | bathroom |
|---|---|---|---|
| living |  |  | f |
| kitchen |  |  | F |
| bathroom |  |  |  |

- `living.bathroom` (preference): No bathroom opens directly onto a living room, by a door or by an open boundary. [architects: architects' rules]
- `kitchen.bathroom` (rule): No bathroom or WC opens directly into a kitchen, by a door or by an open boundary. [architects: architects' rules]
- `access.no_room_as_passage` (rule): No bedroom, bathroom or kitchen is the only way from the entrance to another room of the unit; excepted are a bathroom or storeroom reached from its own bedroom alone and, for the bedroom case, a unit with fewer than two bedrooms. [standard: IPMC 2021 404.4.2; IPMC 2021 503.1]
- `access.bedroom_to_wc` (rule): Every bedroom reaches a bathroom, a WC and a basin, without passing through another bedroom. [standard: IPMC 2021 404.4.3]
- `access.every_room` (rule): Every room of the unit is reached from the entrance by an access zone 0.90 m wide through its corridors, living rooms and dining rooms, and every door of the unit is at least 0.80 m clear. [standard: WBS 2015, basic requirements; SIA 500:2009, secondary excerpt]
- `bedroom.off_corridor` (preference): Bedrooms and bathrooms open off a corridor, not off a living room or a dining room. [architects: architects' rules]
- `living.doors` (preference, reported): Few doors open directly into the living room; the number of doors that touch the living rooms of a unit, its entrance door among them, is reported. [architects: architects' rules]
- `kitchen.adjoins` (preference): The kitchen adjoins the dining room where the unit has one, and the living room where it has none, by a door or by an opening wider than 1.20 m. [standard: WBS 2015 criterion K19]
- `balcony.two_rooms` (preference): The balconies of the unit are reached from at least two rooms of other types. [standard: WBS 2015 criterion K23]
- `arch.kitchen_dining` (rule): In a unit with a dining room, every kitchen adjoins the dining room by a door or by an opening wider than 1.20 m. [architects: architects' rules]
- Every connection that no statement of this table names is allowed. [no source]

### Table 3: units

- `corridor share` (rule): Corridor share: the public corridors together cover at most 8.7 per cent of `plate_area` (built Zurich practice). [practice]
- `unit.programme` (rule): Programme: every unit has exactly its room count in the convention above, and its net floor area (rooms other than balconies) is within plus or minus 10 per cent of `net_area`. Every unit has at least one bathroom; a WC counts as a bathroom (BBV I s.9(1)). Every unit has at least one kitchen and at least one living room. [law: the task's programme]
- `unit.sanitary_count` (rule): A unit of 4 or more rooms (3 bedrooms and a living room) has two sanitary rooms. [standard: WBS 2015, basic requirements]
- `unit.outline` (rule): The rooms of every unit other than its balconies fill at least 0.75 of their convex hull. [practice: built Zurich plans, the value 2 in 100 built units break]
- `unit.angles` (rule): At least 73.2 per cent of the total length of the floor's unit room edges longer than 0.5 m runs within 2 degrees of parallel or perpendicular to a main direction of the outline, as rule 17 of freeze 13 measures it. [practice: built Zurich plans, the value 2 in 100 built units break]
- `arch.circulation` (rule): Circulation as rule 25 states it: the entrance door opens into a public room and every room other than a balcony or storeroom is reached through public rooms only. [architects: architects' rules]
- `arch.bedroom_entry` (rule): Bedroom entry as rule 26 states it: every door or open connection of a bedroom leads to a public room, to a bathroom or storeroom reached only through that bedroom, or to a balcony. [architects: architects' rules]
- `arch.one_kitchen` (rule): A unit has one kitchen only. [architects: architects' rules]
- `arch.one_living` (rule): A unit has one living room only. [architects: architects' rules]
- `arch.one_dining` (rule): A unit has one dining room only. [architects: architects' rules]
- `arch.entrance_dining` (rule): The entrance door does not open into a dining room. [architects: architects' rules]
- `arch.dining_private` (rule): No bedroom or bathroom is connected to a dining room. [architects: architects' rules]
- `arch.dining_only` (rule): A dining room is connected only to a living room, a kitchen or a corridor. [architects: architects' rules]
- `arch.bathroom_facade` (rule): A bathroom takes 1.0 m or more of facade only when the living room and every bedroom have 1.0 m or more of facade. [architects: architects' rules]
- `arch.corridor_facade` (rule): No corridor runs along the facade for 0.30 m or more: a corridor never ends at the facade. [architects: architects' rules]
- `arch.island` (rule): No room of the unit is an island ringed by corridor. [architects: architects' rules]
- `arch.corridor_unneeded` (rule): A unit has no second corridor it does not need: one whose removal still leaves the entrance reached and every room it serves reached through public rooms or sharing 0.80 m of wall with another corridor. [architects: architects' rules]
- `arch.corridor_leg` (rule): No corridor has a dead leg of 1.5 m2 or more beyond the doors and openings it serves. [architects: architects' rules]
- `arch.corridor_boxy` (rule): The corridors, closed over gaps of 0.45 m, hold no disc of 2.7 m: a corridor is linear and never contains a boxy hall. [architects: architects' rules]
- `arch.corridor_waste` (rule): Corridors take at most 0.16 of the unit's net room area (every room but balconies). [architects: architects' rules]
- `arch.area_order` (rule): The area order holds: a plan fails when all three of its parts break (no room larger than the largest living room, a bathroom smaller than the smallest bedroom, a storeroom not larger than the smallest bathroom), or when its corridors together are larger than its living and dining rooms. [architects: architects' rules]
- `arch.living_pinch` (rule): No living room is pinched in two: narrowed by half of 2.134 m on each side it does not fall into two or more parts of 6.5 m2 or more. [architects: architects' rules]
- `arch.living_fill` (rule): Every living room fills at least 0.75 of its smallest enclosing rectangle. [architects: architects' rules]
- `arch.living_proportion` (rule): No living room is longer than 2.05 times its width, read on its smallest enclosing rectangle. [architects: architects' rules]
- `arch.bathroom_proportion` (preference): The largest bathroom is not longer than 2.05 times its width, read on its smallest enclosing rectangle. [architects: architects' rules]
- `arch.kitchen_proportion` (rule): An independent kitchen is not longer than 2.05 times its width; a kitchen open to the living room along 0.9 or more of its long side is at least 1.5 m wide. [architects: architects' rules]
- `arch.kitchen_link` (rule): In a unit with no dining room, a kitchen with no door or opening (clause T-CONNECT) to the living room fails when it shares less than 1.5 m of wall with the living room or its door is more than 3.0 m (or no route) from the nearest door or opening of the living room. [architects: architects' rules]
- `arch.kitchen_attached` (preference): In a unit with no dining room, a kitchen with no door or opening to the living room, sharing 1.5 m or more of wall with it and entered from a hall within 3.0 m of it, is scored as a soft failure. [architects: architects' rules]
- `arch.bathrooms_side_by_side` (preference): No two bathrooms connected to one room sit side by side (0.30 m or less apart along 0.50 m or more) or have their doors onto that room 4.0 m or less apart. [architects: architects' rules]
- `arch.storeroom` (rule): Every storeroom holds a disc of 0.90 m and is not longer than 3.0 times its width. [architects: architects' rules]
- `arch.narrow_piece` (rule): No room other than a balcony is narrower than 0.90 m or holds a piece of 0.35 m2 or more narrower than 0.90 m, measured with a square opening. [architects: architects' rules]
- `arch.living_far` (preference): The walk from the entrance to the living room is at most 8.0 m, except in a corner unit (3.0 m or more of facade in two directions). [architects: architects' rules]
- `arch.bedroom_width` (preference): Every bedroom is at least 2.5 m wide where it is usable, read after a square opening of 0.90 m. [architects: architects' rules]
- `arch.balcony_kitchen` (preference): The balconies together are at most 2.0 times the area of the kitchens. [architects: architects' rules]
- `arch.living_access` (rule): The living room is reached from the unit's entrance door without crossing a dining room: the entrance door opens into the living room or into a dining room or kitchen open to it (clause T-CONNECT), a corridor joins it, or another route that crosses no dining room leads to it; a dining room may join both sides, but it is never the only path. [architects: architects' rules]
- `arch.balcony_access` (rule): In a unit with a balcony, the kitchen is not the only room that reaches the balconies: some room that is not a kitchen has a door or opening (clause T-CONNECT) to a balcony. [architects: architects' rules]
- `arch.facade_niche` (rule): No bedroom, living room, dining room or kitchen holds a niche at a step of the building outline: a piece outside the room's largest rectangle (taken in the room's main wall direction) that holds no door or opening, is bounded only by corners whose two walls lie on the floor outline or a core, measures 1.0 m2 or more, is at least 0.5 times as deep as its mouth is wide, and fills at least 0.6 of its own smallest enclosing rectangle. [architects: architects' rules]
- `arch.kitchen_size` (preference): The largest kitchen is at most 0.68 times the area of the largest living room. [architects: architects' rules]
- `arch.living_size` (rule): The largest living room is at least 0.94 times the area of the largest bedroom. [architects: architects' rules]
- `arch.room_niche` (preference): No bedroom, living room, dining room or kitchen holds a niche behind its own walls: a piece as in arch.facade_niche (1.0 m2 or more, 0.5 times as deep as its mouth is wide, filling 0.6 of its rectangle, no door or opening) bounded by at least one corner that the plan's walls make. [architects: architects' rules]
- `arch.living_corner` (preference): In a corner unit (a unit holding an exposed corner of the building, a balcony counted with the living room it opens to), the living room holds an exposed corner. [architects: architects' rules]
- `arch.entrance_view` (preference): No bathroom door stands in straight view of the entrance door: inside a strip as wide as the entrance door, at any depth, with clear sight between the two doors. [architects: architects' rules]
- `arch.corridor_end` (rule): No corridor of 6.0 m or more, measured along its centre line, ends at the outer boundary of the unit: at its end farthest from the entrance door, less than 0.90 m, or less than half, of the corridor's end edge lies on the unit's boundary, so that a room and not the unit's outer wall closes the corridor. [architects: architects' rules]
- `arch.kitchen_over_living` (rule): The largest kitchen of a unit is not larger than its largest living room. [architects: architects' rules]

---

Output instructions for this run:

- Write your answer, the JSON object and nothing else, to the file layout.json in your working folder.
- The file holds exactly one JSON object in the shape the task above defines, with no Markdown fence and no text around it.
- You may use the tools you have, for example to write and run your own code that draws and checks the layout.
- You may grade the current file with this exact command, run from your working folder, at most 6 times in all:
  sudo -n /usr/local/bin/grade layout.json
  It prints the converter report of the draft (the spaces, areas and doors your walls make, facts of geometry only), then its grade record: the three verdicts (building code, built practice, architects' preferences), the first failing check of each and the detail of every check. If a verdict is not PASS, revise the draft to fix that group's first failing check, write it again and grade it again.
- The file as it stands when you finish is your final answer.
- After the final write, reply with the single word: done
