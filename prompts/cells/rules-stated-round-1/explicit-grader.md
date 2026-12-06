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

The floor is graded by the rules below in three groups, and each group gets its own verdict: rules 1 to 13 (building code), rules 14 to 24 (built practice) and rules 25 to 31 (architects' preferences). Within each group the rules are checked in order, and the first rule broken is that group's verdict.

Building code: the task's programme and geometry, and the Zurich planning and building law (PBG, BBV I), the fire protection directive (VKF 16-15) and the accessibility standard (SIA 500).

1. Programme: every unit has exactly its room count in the convention above, and its net floor area (rooms other than balconies) is within plus or minus 10 per cent of `net_area`. Every unit has at least one bathroom; a WC counts as a bathroom (BBV I s.9(1)). Every unit has at least one kitchen and at least one living room.
2. Geometry: rooms, corridors are valid, non-overlapping polygons inside the outline and outside every core polygon.
3. Wall thickness: no wall and no facade is thicker than 0.45 m.
4. Tiling: the rooms, corridors, cores, doors and walls cover at least 95 per cent of the outline. Floor that no label claims and no wall fills is unused, and so is wall drawn side by side or overlapping into a slab well over 0.45 m thick.
5. Demising: different units never touch, and no unit touches a corridor or core without a wall between them. Every unit is one connected region through its doors and open connections.
6. Unit access: every unit has exactly one entrance door, onto a public corridor or directly onto a staircase.
7. Entrance doors: at least 0.90 m clear width (VKF 16-15, 2.4.5). Clear width is the opening width less 0.05 m for the frame, so the opening is at least 0.95 m.
8. Room doors: at least 0.80 m clear width (SIA 500), required only on floors with more than 8 units.
9. Corridor width: the escape route from every entrance door to a staircase is at least 1.20 m wide along the corridors (VKF 16-15, 2.4.5): a 1.20 m disc can travel through the corridors from the door to the staircase. Doors and lifts on the route do not count toward this width.
10. Escape length: from every indoor point of a unit (balconies excluded), walking through the unit's doors, the entrance door and the corridors (lifts may be crossed), the route to the nearest staircase is at most 35 m when one staircase is reachable and at most 50 m when two or more are (VKF 16-15, 2.4.3).
11. Exit count: a floor of up to 900 m² needs one vertical escape route, a larger floor two (VKF 16-15, 2.4.2); every unit must reach that many staircases.
12. Room minimum: every bedroom and living room is at least 10 m² (PBG 303).
13. Window wall: every bedroom and living room has at least 1.0 m of exterior wall (lying on the outline within the wall thickness) or faces a balcony of its own unit (PBG 302).

Built practice: limits measured on built Zurich apartment plans, each set where about 2 in 100 built units break it, and the glazing rule of the PBG.

14. Room proportion: in every bedroom and living room, the short side of the smallest rectangle, at any rotation, that encloses the room is at least 0.37 times its long side (built Zurich practice).
15. Kitchen area: every kitchen is at least 3.2 m² (built Zurich practice).
16. Bathroom area: every bathroom, a WC included, is at least 1.2 m² (built Zurich practice).
17. Angle regularity: no bedroom, living room or kitchen has an interior angle below 45 degrees. At least 73.2 per cent of the total length of unit room edges longer than 0.5 m runs within 2 degrees of parallel or perpendicular to a main direction of the outline. A main direction is a direction shared, within 5 degrees and modulo 90 degrees, by outline edges that together make up at least 10 per cent of the outline's length (built Zurich practice).
18. Corridor share: the public corridors together cover at most 8.7 per cent of `plate_area` (built Zurich practice).
19. Bathroom width: in every unit, the short side of the smallest rectangle, at any rotation, that encloses its largest bathroom is at least 1.26 m (built Zurich practice).
20. Kitchen shape: every kitchen covers at least 0.759 of the area of the smallest rectangle, at any rotation, that encloses it (built Zurich practice).
21. Glazing area: every bedroom and living room has enough facade (its edges on the outline within the wall thickness, or along a balcony) that the facade length times a glazing height of 1.4 m is at least one tenth of its floor area (PBG 302(2)).
22. Daylight reach: at least half of the floor area of every bedroom and living room lies within 6 m of its facade (as in rule 21) and in a straight line of sight to it inside the room (built Zurich practice).
23. Hallway ends: in every corridor inside a unit, measured along the corridor's centre line, each end lies at most 4.31 m beyond the second door or open connection counted from that end (built Zurich practice).
24. Storeroom size: in every unit, the largest storeroom has at most 0.72 times the floor area of the unit's smallest bedroom (built Zurich practice).

Architects' preferences: rules set by two practising architects from their review of plans.

25. Circulation: corridors inside the unit, living rooms and dining rooms are public, and bedrooms, kitchens and bathrooms are private; the entrance door opens into a public room, and every room other than a balcony or storeroom is reached from that room through doors and open connections that pass through public rooms only, except a bathroom reached through a bedroom or another bathroom (never through a kitchen) when the unit also has a bathroom reached through public rooms only (architects' preference).
26. Bedroom entry: every door or open connection of a bedroom leads to a public room (a corridor inside the unit, a living room or a dining room), to a bathroom or storeroom reached only through that bedroom, or to a balcony (architects' preference).
27. Kitchen size: no kitchen is larger in floor area than the unit's largest living room (architects' preference).
28. Kitchen proportion: a kitchen that lies against a living room with no wall between them along at least 90 per cent of one long side of the smallest rectangle, at any rotation, that encloses it has a short side of that rectangle of at least 1.5 m; every other kitchen has a long side of that rectangle at most 2 times its short side (architects' preference).
29. Living room shape: no living room is pinched in two: the area that a disc of 1.5 m diameter can cover while moving inside the living room forms at most one part of 4 m² or more (architects' preference).
30. Bathroom count: every unit with three or more bedrooms has at least two bathrooms; a WC counts as a bathroom (architects' preference).
31. Bathroom door placement: no bathroom door faces the unit's entrance door, that is, no bathroom door whose centre lies less than 2 m in front of the entrance door, within a strip as wide as the entrance door plus 0.3 m on each side, runs within 20 degrees of parallel to the entrance door with a clear line of sight to it inside the unit (architects' preference).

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
