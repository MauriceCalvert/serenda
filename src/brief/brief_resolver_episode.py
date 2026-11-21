"""The woven EPISODE resolvers, split from ``brief_resolver`` (M008: that module stands over the cap and may not grow).

Two genre-YAML keys name mined data the woven episodes read, each a name and nothing else here (the reader asserts the
data):

- ``episode_sequences:`` -- the slice of data/mined/nvoice/episode_sequences each episode draws its sequence step from
  (``planner.episode_sequence_draw``, 2026-10-03);
- ``episode_idiom:`` -- the Bach POPULATION block of data/mined/nvoice/episode_idiom/episode_idiom.yaml whose idiom
  the FRAGEN episodes follow (design_fortspinnung.md S8.5.2). Routed to the plan (``FormalPlan.episode_idiom``), where
  it is the WALKING-BASS switch: a plan naming one walks every planned episode (``weave.weave_walk_fill``, design
  S8.13, approved by his ear S8.13.14), reading the population's rest, seat table and bass figures; none, the march.

And one names the mined data the woven STATEMENTS read:

- ``restatement_variation:`` -- the slice of mined restatement counts (a `toccata_fugue_ideas` file's ``slice``, its
  ``variation`` block) each middle statement of the complex is VARIED by at plan time (``planner.entry_variation``;
  docs/Tier3_Design/toccata/toccata_implement.md S4a, V); none, every statement plain.

And one fact the suite hands a movement: ``opening_cell:`` -- the work's opening cell, its signed diatonic intervals
(`assembly.opening_cell`; toccata_implement.md S4c item 8), which the subject draw ranks its rows' heads against.

All default to "" (the cell to ()): a genre without them is byte-identical. Defensive: external data, so a non-string throws. The
episode idiom and the restatement slice ride the brief together (`ResolvedBrief.woven_idioms`).
"""
from common.domain_woven_idioms import WovenIdioms


def _named(*, merged: dict, key: str, where: str) -> str:
    name: object = merged.get(key, "")
    assert isinstance(name, str), f"{key} must name {where}, got {name!r}; fix the genre file"
    return name


def resolve_episode_sequences(merged: dict) -> str:
    """The genre's ``episode_sequences:`` slice (module docstring)."""
    return _named(merged=merged, key="episode_sequences", where="a slice of data/mined/nvoice/episode_sequences")


def resolve_episode_idiom(merged: dict) -> str:
    """The genre's ``episode_idiom:`` population block (module docstring)."""
    return _named(merged=merged, key="episode_idiom",
                  where="a block of data/mined/nvoice/episode_idiom/episode_idiom.yaml")


def resolve_restatement_variation(merged: dict) -> str:
    """The ``restatement_variation:`` slice (module docstring)."""
    return _named(merged=merged, key="restatement_variation",
                  where="the slice of a data/mined/manualiter_toccata/fugue_ideas.yaml-style restatement file")


def resolve_woven_idioms(merged: dict) -> WovenIdioms:
    """The brief's woven idioms (`common.domain_woven_idioms`), each read flat from *merged*."""
    closing_bars: object = merged.get("closing_episode_bars", 0)
    assert type(closing_bars) is int and closing_bars >= 0, "closing_episode_bars must be a nonnegative integer"
    return WovenIdioms(closing_episode_bars=closing_bars, episode_idiom=resolve_episode_idiom(merged),
                       restatement_variation=resolve_restatement_variation(merged),
                       opening_cell=resolve_opening_cell(merged),
                       development_keys=resolve_development_keys(merged),
                       avoid_subjects=resolve_avoid_subjects(merged))


def resolve_avoid_subjects(merged: dict) -> tuple[str, ...]:
    """The ``avoid_subjects:`` the suite hands a movement: the library stems its earlier movements played."""
    stems: object = merged.get("avoid_subjects", ())
    assert isinstance(stems, (list, tuple)) and all(isinstance(s, str) and s for s in stems), (
        f"avoid_subjects must be a list of library stems, got {stems!r}; the suite writes it (assembly.suite_composer)")
    return tuple(stems)


def resolve_development_keys(merged: dict) -> int:
    """The ``development_keys:`` the imitative route's development visits (toccata_implement.md S4e); 0 the draw's.
    2 is the one-shorter route a woven development seats when it cannot seat the drawn three-key one
    (`driver_route.shorter_route`)."""
    keys: object = merged.get("development_keys", 0)
    assert keys in (0, 1, 2) and not isinstance(keys, bool), (
        f"development_keys is 0 (the genre's own route draw), 2 (two development keys: driver_route's shorter route) "
        f"or 1 (one development key, the route a long subject "
        f"walks: imitative_journey.LONG_SUBJECT_ROUTE_LENGTHS), got {keys!r}; fix the genre or suite file")
    return int(keys)


def resolve_opening_cell(merged: dict) -> tuple[int, ...]:
    """The ``opening_cell:`` the suite hands a movement (`assembly.opening_cell`): signed diatonic intervals."""
    cell: object = merged.get("opening_cell", ())
    assert isinstance(cell, (list, tuple)) and all(isinstance(i, int) and not isinstance(i, bool) for i in cell), (
        f"opening_cell must be a list of signed diatonic intervals, got {cell!r}; the suite writes it "
        f"(assembly.opening_cell)")
    return tuple(cell)
