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
