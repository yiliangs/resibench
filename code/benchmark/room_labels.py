"""Room labels of built flats from the source subtype and the door graph.

MSD tags most habitable rooms ROOM, with no word on whether a ROOM is a living room, a dining
room or a bedroom; the v0 vocabulary (build_instances.VOCAB) reads every ROOM as a bedroom, which
puts a living room behind "bedrooms" and fails the circulation check on a labelling artefact. The
rules L1 to L5 and L7 below are author decision, 2026-11-14; they run once, in the v1 builder,
on the answer rooms, so the answer, the programme and every built-flat grading path read the same types.
Generated flats keep the model's own room types: only rooms that carry a source subtype are
relabelled here.

A link is an edge of grade.unit_room_graph (a door, or rooms closer than grade.OPEN), the graph
grade.circ_graph builds. A non-service neighbour is any linked room that is not a bathroom,
storeroom or balcony (author decision, 2026-11-14).
"""
from __future__ import annotations

LIVING_SUBTYPES = {"LIVING_ROOM", "LIVING_DINING"}
HABITABLE_SUBTYPES = {"BEDROOM", "ROOM"} | LIVING_SUBTYPES
SERVICE_TYPES = {"bathroom", "storeroom", "balcony"}


def label_flat(subtypes, types, areas, adj, entry):
    """(types, rules) for one flat. subtypes: source subtype per room; types: the VOCAB type per
    room (L1 base); areas: room areas; adj: {room: set of linked rooms}; entry: the entrance room
    index or None. rules lists the rules that changed or classified the flat, in order: "L7"
    hall tagged bathroom, "L2" studio, "L3" largest bedroom made the living room, "L4" no living room, "L5" dining.
    All rules are author decision, 2026-11-14, L3 as amended on 2026-11-18."""
    typ = list(types)
    n = len(typ)
    rules = []
    # L1: BEDROOM is a bedroom and LIVING_ROOM, LIVING_DINING a living room; the rest as VOCAB.
    for i, s in enumerate(subtypes):
        if s == "BEDROOM":
            typ[i] = "bedroom"
        elif s in LIVING_SUBTYPES:
            typ[i] = "living"
    habitable = [i for i, s in enumerate(subtypes) if s in HABITABLE_SUBTYPES]
    rooms = [i for i, s in enumerate(subtypes) if s == "ROOM"]
    has_living = any(s in LIVING_SUBTYPES for s in subtypes)

    def nonservice(i):
        return sum(typ[j] not in SERVICE_TYPES for j in adj.get(i, ()))

    def to_kitchen(i):
        return any(typ[j] == "kitchen" for j in adj.get(i, ()))

    # L7 (author decision, 2026-11-14): a source BATHROOM that is the entrance room, links to 2+
    # non-service rooms and is not the flat's only source BATHROOM is a hall MSD tagged bathroom,
    # and is labelled corridor. It runs before L4 and L5 so the hall counts as a non-service
    # neighbour there.
    if (entry is not None and subtypes[entry] == "BATHROOM" and nonservice(entry) >= 2
            and sum(s == "BATHROOM" for s in subtypes) >= 2):
        typ[entry] = "corridor"
        rules.append("L7")
    # L2: a studio, exactly one habitable room, makes that room the living room.
    if len(habitable) == 1:
        typ[habitable[0]] = "living"
        return typ, rules + ["L2"]
    # L3 (author decision, 2026-11-18): 2+ source bedrooms with no living room and no ROOM make
    # the largest bedroom the living room. A flat with no habitable room keeps no living room.
    if sum(s == "BEDROOM" for s in subtypes) >= 2 and not has_living and not rooms:
        beds = [i for i, s in enumerate(subtypes) if s == "BEDROOM"]
        typ[max(beds, key=lambda i: (areas[i], -i))] = "living"
        return typ, rules + ["L3"]
    living = set()
    if not has_living and rooms:
        # L4: hub candidates are ROOMs with 2+ non-service neighbours, or the entrance room.
        cand = [i for i in rooms if nonservice(i) >= 2 or i == entry]
        if cand:
            liv = max(cand, key=lambda i: (nonservice(i), areas[i], -i))
            for i in cand:
                typ[i] = "living" if i == liv else "dining" if to_kitchen(i) else "bedroom"
            living = {liv}
        else:
            liv = max(rooms, key=lambda i: (areas[i], -i))
            typ[liv] = "living"
            living = {liv}
        rules.append("L4")
    # L5: a ROOM that is not the living room, is linked to the kitchen and has 2+ non-service
    # neighbours is a dining room, in any flat.
    din = [i for i in rooms if i not in living and typ[i] != "dining"
           and to_kitchen(i) and nonservice(i) >= 2]
    for i in din:
        typ[i] = "dining"
    if din:
        rules.append("L5")
    assert len(typ) == n
    return typ, rules


def label_unit(rooms, doors, entrances):
    """(types, rules) for one built unit given geometry. rooms: [(subtype, VOCAB type, geometry)];
    doors: every door geometry of the floor; entrances: the entrance door geometries of the
    floor. The graph and the entrance room are grade.circ_graph's, on provisional types with
    every ROOM read as a living room (so a ROOM at the entrance can be the entrance room)."""
    import grade as G
    prov = [("living" if s == "ROOM" else "bedroom" if s == "BEDROOM"
             else "living" if s in LIVING_SUBTYPES else t, g) for s, t, g in rooms]
    ent = [e for e in entrances
           if any(e.buffer(G.TOUCH).intersects(g) for _s, _t, g in rooms)]
    if len(ent) == 1:
        _typ, adj, _hub, entry = G.circ_graph(prov, doors, ent[0])
    else:
        adj = {a: set() for a in range(len(rooms))}
        for a, b in G.unit_room_graph([g for *_x, g in rooms], doors):
            adj[a].add(b); adj[b].add(a)
        entry = None
    return label_flat([s for s, _t, _g in rooms], [t for _s, t, _g in rooms],
                      [g.area for *_x, g in rooms], adj, entry)
