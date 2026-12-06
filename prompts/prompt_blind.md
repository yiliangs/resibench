# Task: lay out a residential floor

You are given one floor of a multi-unit residential building in the canton of Zurich, Switzerland: its outline, its vertical cores (staircases, lifts, shafts), the number of apartments (units) and, for each unit, its size in the Swiss room convention and its target net floor area. Lay out the whole floor: every room of every unit, the public corridor or corridors, and every door. The floor must be a good plan, one that experienced residential architects would approve, and one that would be approved for a building permit in the canton of Zurich. {{#once}}You have no tools; work it out and answer directly.{{/once}}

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

Two limits apply to the drawing: no wall and no facade is thicker than {{WALL_MAX}} m, and the rooms, corridors, cores, doors and walls together cover at least {{TILE_MIN_PCT}} per cent of the outline.

{{#once}}Return the JSON object only.{{/once}}
