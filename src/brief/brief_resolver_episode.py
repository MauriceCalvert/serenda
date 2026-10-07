"""The woven EPISODE resolvers, split from ``brief_resolver`` (M008: that module stands over the cap and may not grow).

Two genre-YAML keys name mined data the woven episodes read, each a name and nothing else here (the reader asserts the
data):

- ``episode_sequences:`` -- the slice of data/mined/nvoice/episode_sequences each episode draws its sequence step from
  (``planner.episode_sequence_draw``, 2026-10-03);
- ``episode_idiom:`` -- the Bach POPULATION block of data/mined/nvoice/episode_idiom/episode_idiom.yaml whose idiom
  the FRAGEN episodes follow (design_fortspinnung.md S8.5.2). Routed to the plan (``FormalPlan.episode_idiom``), where
  it is the WALKING-BASS switch: a plan naming one walks every planned episode (``weave.weave_walk_fill``, design
  S8.13, approved by his ear S8.13.14), reading the population's rest, seat table and bass figures; none, the march.

Both default to "": a genre without them is byte-identical. Defensive: external data, so a non-string throws.
"""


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
