"""The display names and groups of the statements of rule set v2, as the freeze-16 figures print them.

benchmark/clauses.toml states each v2 statement as a sentence; papers/paper2/f16/rules.json carries
that sentence, the statement id, its tier and whether it is a rule or a preference. A figure cell has
room for two to four words, so each statement of tiers 1 to 4 gets a short plain name taken from its
sentence, and a group (a room or a topic) that the check ladder sorts it into. Both are agent
judgment, written 2026-12-01 for the figures only: the clause sentence stays the statement of record,
and a name that misreads its sentence is corrected here. Tier 0 (no requirement) is not drawn and has
no name. covered() asserts that the names cover the v2 statements exactly, none missing, none unused.
"""
from __future__ import annotations

# group order on the figure: the floor and its escape first, then the unit, then room by room
GROUPS = ("Floor and escape", "Unit", "Access", "Corridor", "Living", "Kitchen", "Dining", "Bedroom",
          "Bathroom", "Storeroom", "Balcony")

# statement id: (group, display name)
NAMES = {
    # tier 1, the law
    "geometry admission": ("Floor and escape", "valid room polygons"),
    "wall thickness": ("Floor and escape", "wall thickness"),
    "tiling": ("Floor and escape", "outline covered"),
    "demising": ("Floor and escape", "units walled apart"),
    "unit access": ("Floor and escape", "one entrance door"),
    "entrance door width": ("Floor and escape", "entrance door width"),
    "room door width": ("Floor and escape", "room door width"),
    "corridor width": ("Floor and escape", "escape corridor width"),
    "escape length": ("Floor and escape", "escape route length"),
    "exit count": ("Floor and escape", "staircase count"),
    "unit.programme": ("Unit", "room count and area"),
    "living.size": ("Living", "living room size"),
    "living.facade": ("Living", "living window wall"),
    "kitchen.size": ("Kitchen", "closed kitchen size"),
    "kitchen.facade": ("Kitchen", "kitchen window wall"),
    "bedroom.size": ("Bedroom", "bedroom size"),
    "bedroom.facade": ("Bedroom", "bedroom window wall"),
    # tier 2, built practice
    "unit.angles": ("Unit", "orthogonal edges"),
    "unit.outline": ("Unit", "compact unit outline"),
    "corridor share": ("Corridor", "public corridor share"),
    "corridor.ends": ("Corridor", "short corridor ends"),
    "corridor.overwidth": ("Corridor", "corridor overwidth"),
    "corridor.size": ("Corridor", "unit corridor share"),
    "living.facade.reach": ("Living", "living facade reach"),
    "living.proportion": ("Living", "living proportion"),
    "living.shape": ("Living", "living room shape"),
    "living.width.built": ("Living", "living room width"),
    "kitchen.shape": ("Kitchen", "kitchen shape"),
    "bedroom.facade.reach": ("Bedroom", "bedroom facade reach"),
    "bedroom.proportion": ("Bedroom", "bedroom proportion"),
    "bedroom.shape": ("Bedroom", "bedroom shape"),
    "bedroom.width": ("Bedroom", "bedroom width"),
    "bathroom.proportion": ("Bathroom", "bathroom proportion"),
    "bathroom.shape": ("Bathroom", "bathroom fill"),
    "storeroom.proportion": ("Storeroom", "storeroom proportion"),
    "storeroom.size": ("Storeroom", "storeroom size cap"),
    # tier 3, published standards
    "access.every_room": ("Access", "access zone to rooms"),
    "access.no_room_as_passage": ("Access", "no room as passage"),
    "access.bedroom_to_wc": ("Access", "bedroom reaches bath"),
    "corridor.width": ("Corridor", "unit corridor width"),
    "corridor.width.pref": ("Corridor", "wide unit corridor"),
    "corridor.turning": ("Corridor", "door turning square"),
    "living.width": ("Living", "living least dimension"),
    "living.width.pref": ("Living", "one wide room"),
    "kitchen.width": ("Kitchen", "closed kitchen width"),
    "kitchen.adjoins": ("Kitchen", "kitchen by dining"),
    "dining.width": ("Dining", "dining room width"),
    "bedroom.first": ("Bedroom", "one large bedroom"),
    "bedroom.width.pref": ("Bedroom", "rooms 3 m wide"),
    "bathroom.main": ("Bathroom", "main bathroom size"),
    "bathroom.second": ("Bathroom", "second bathroom size"),
    "unit.sanitary_count": ("Bathroom", "two sanitary rooms"),
    "storeroom.width": ("Storeroom", "storeroom width"),
    "balcony.present": ("Balcony", "private balcony"),
    "balcony.two_rooms": ("Balcony", "two-room balcony"),
    # tier 4, architects' rules
    "arch.area_order": ("Unit", "room area order"),
    "arch.facade_niche": ("Unit", "no facade niche"),
    "arch.room_niche": ("Unit", "no room niche"),
    "arch.narrow_piece": ("Unit", "no narrow piece"),
    "arch.circulation": ("Access", "public circulation"),
    "arch.entrance_dining": ("Access", "entry not into dining"),
    "arch.living_access": ("Access", "living before dining"),
    "arch.corridor_boxy": ("Corridor", "no boxy hall"),
    "arch.corridor_end": ("Corridor", "no long dead end"),
    "arch.corridor_facade": ("Corridor", "corridor off facade"),
    "arch.corridor_leg": ("Corridor", "no dead corridor leg"),
    "arch.corridor_unneeded": ("Corridor", "no spare corridor"),
    "arch.corridor_waste": ("Corridor", "corridor area cap"),
    "arch.island": ("Corridor", "no corridor island"),
    "arch.one_living": ("Living", "one living room"),
    "arch.living_size": ("Living", "living over bedroom"),
    "arch.living_fill": ("Living", "living room fill"),
    "arch.living_proportion": ("Living", "living not elongated"),
    "arch.living_pinch": ("Living", "living not pinched"),
    "arch.living_corner": ("Living", "living takes corner"),
    "arch.living_far": ("Living", "living near entrance"),
    "living.bathroom": ("Living", "no bath off living"),
    "living.doors": ("Living", "few living doors"),
    "arch.one_kitchen": ("Kitchen", "one kitchen"),
    "arch.kitchen_over_living": ("Kitchen", "kitchen under living"),
    "arch.kitchen_proportion": ("Kitchen", "kitchen proportion"),
    "arch.kitchen_dining": ("Kitchen", "kitchen adjoins dining"),
    "arch.kitchen_link": ("Kitchen", "kitchen linked to living"),
    "arch.kitchen_attached": ("Kitchen", "kitchen beside living"),
    "arch.kitchen_size": ("Kitchen", "kitchen area ratio"),
    "kitchen.bathroom": ("Kitchen", "no bath off kitchen"),
    "arch.one_dining": ("Dining", "one dining room"),
    "arch.dining_only": ("Dining", "dining links"),
    "arch.dining_private": ("Dining", "no private off dining"),
    "arch.bedroom_entry": ("Bedroom", "bedroom entry"),
    "arch.bedroom_width": ("Bedroom", "usable bedroom width"),
    "bedroom.off_corridor": ("Bedroom", "bedrooms off corridor"),
    "arch.bathroom_facade": ("Bathroom", "bathroom facade last"),
    "arch.bathroom_proportion": ("Bathroom", "bath not elongated"),
    "arch.bathrooms_side_by_side": ("Bathroom", "bathrooms apart"),
    "arch.entrance_view": ("Bathroom", "bath out of view"),
    "arch.storeroom": ("Storeroom", "usable storeroom"),
    "arch.balcony_access": ("Balcony", "balcony not via kitchen"),
    "arch.balcony_kitchen": ("Balcony", "balcony size cap"),
}


def covered(statements: list[dict]) -> None:
    """Assert that every statement of tiers 1 to 4 has a name and a known group, and no name is unused."""
    drawn = {s["id"] for s in statements if s["tier"] > 0}
    assert len(drawn) == sum(1 for s in statements if s["tier"] > 0), "duplicate statement id"
    assert drawn - set(NAMES) == set(), sorted(drawn - set(NAMES))
    assert set(NAMES) - drawn == set(), sorted(set(NAMES) - drawn)
    for sid, (group, name) in NAMES.items():
        assert group in GROUPS, (sid, group)
        assert 2 <= len(name.split()) <= 4, (sid, name)
    assert len({n for _, n in NAMES.values()}) == len(NAMES), "two statements share a display name"


# The architects' verdict (freeze 18, clause:V2-VERDICT-ARCHITECTS) fails when a unit has a cut of step death; its
# first failure is that cut, named by its id in the unit score (benchmark/unit_score.json), not a statement.
# Plain names for a figure's chip, written 2026-12-04 as agent judgment from the cut ids; an id with no rule
# below is shown by its words.
_TYPE = {"kitchen": "kitchen", "living": "living room", "bathroom": "bathroom", "bedroom": "bedroom",
         "dining": "dining room", "corridor": "corridor", "balcony": "balcony", "storeroom": "storeroom"}


def cut_name(cut: str) -> str:
    """A short plain name of a unit-score cut id such as connectivity.through_kitchen_living."""
    fam, _, kind = cut.partition(".")
    t = lambda x: _TYPE.get(x, x)  # noqa: E731
    if fam == "connectivity" and kind.startswith("through_"):
        thr, _, to = kind[len("through_"):].partition("_")
        return f"{t(to)} reached only through the {t(thr)}"
    if fam == "connectivity" and kind.startswith("pair_") and kind.endswith("_no_path"):
        a, _, b = kind[len("pair_"):-len("_no_path")].partition("_")
        return f"no path from {t(a)} to {t(b)}"
    if fam == "connectivity" and kind.startswith("entry_"):
        return f"entrance opens into the {t(kind[len('entry_'):])}"
    if fam == "connectivity" and kind == "arch.bedroom_entry":
        return "bedroom entry"
    if fam == "programme" and kind.startswith("missing_"):
        return f"no {t(kind[len('missing_'):])}"
    if fam == "shape":
        base, _, tail = kind.partition("_")
        return f"{t(base)} too narrow" if tail == "narrow" else f"{t(base)} shape"
    if fam == "narrow":
        return f"{t(kind)} too narrow"
    names = {"size.bathroom_share": "bathrooms too large a share", "size.corridor_share": "corridor too large a share",
             "size.living_proportion": "living room proportion", "size.living_too_small": "living room too small",
             "size.dining_over_living": "dining larger than living"}
    return names.get(cut, cut.replace(".", " ").replace("_", " "))
