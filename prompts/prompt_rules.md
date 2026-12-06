# Task: lay out a residential floor

You are given one floor of a multi-unit residential building in the canton of Zurich, Switzerland: its outline, its vertical cores (staircases, lifts, shafts), the number of apartments (units) and, for each unit, its size in the Swiss room convention and its target net floor area. Lay out the whole floor: every room of every unit, the public corridor or corridors, and every door. The floor must be one that would be approved for a building permit in the canton of Zurich. {{#once}}You have no tools; work it out and answer directly.{{/once}}

## Input

All coordinates are in metres, in a plane with x to the right and y up. The bounding box of the outline starts at (0, 0).

- `outline`: the outer face of the floor's exterior walls, a closed polygon given as a list of [x, y] vertices (the closing vertex is not repeated). `plate_area` is its area in m².
- `cores`: fixed polygons you must keep clear and must not change. `type` is `staircase`, `elevator` (a lift) or `shaft`. A polygon is a list of [x, y] vertices, or an object `{"exterior": [...], "holes": [[...], ...]}`.
- `units`: the number of units.
- `programme`: for each unit (`unit_index` from 0), `rooms`, its size in the Swiss room convention (every bedroom and every living room counts one room, the kitchen adds a half, so a 3.5-room unit has a living room, two bedrooms and a kitchen), and `net_area`, its target net floor area in m² (the floor area of its rooms, balconies excluded).

```json
{{INSTANCE_JSON}}
```

{{OUTPUT}}


## Rules

The floor is graded by the rules below in three groups, and each group gets its own verdict: rules 1 to 13 (building code), rules 14 to 24 (built practice) and rules 25 to 31 (architects' preferences). Within each group the rules are checked in order, and the first rule broken is that group's verdict.

Building code: the task's programme and geometry, and the Zurich planning and building law (PBG, BBV I), the fire protection directive (VKF 16-15) and the accessibility standard (SIA 500).

1. Programme: every unit has exactly its room count in the convention above, and its net floor area (rooms other than balconies) is within plus or minus 10 per cent of `net_area`. Every unit has at least one bathroom; a WC counts as a bathroom (BBV I s.9(1)). Every unit has at least one kitchen and at least one living room.
2. Geometry: rooms, corridors are valid, non-overlapping polygons inside the outline and outside every core polygon.
3. Wall thickness: no wall and no facade is thicker than {{WALL_MAX}} m.
4. Tiling: the rooms, corridors, cores, doors and walls cover at least 95 per cent of the outline. Floor that no label claims and no wall fills is unused, and so is wall drawn side by side or overlapping into a slab well over {{WALL_MAX}} m thick.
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

{{#once}}Return the JSON object only.{{/once}}
