"""A genre's PER-FORMATION keys (stage KB3.4, `output/nvoice_parts/kb3/design_kb34.md`; nvoice_parts.md S2.5).

A genre that admits several voice counts (`voice_counts`) composes each on its own formation, and some of its keys
differ by formation: the keyboard prelude's texture preset (`runner_companions_2v` on keyboard_2,
`runner_companions_3v` on keyboard_3), its register slice (`preludes` / `preludes_3v`) and R10's metre exclusions
(4/4 only at three voices). Such a key is written as a MAPPING keyed by formation name; `project_formation_keys`
replaces it with the consort's formation's entry. A key written as a plain value is the same at every formation and
passes unchanged -- every fixed-count genre, and every written `.brief`, which records the resolved scalars.
"""
from collections.abc import Mapping

# The keys a genre may write per formation, each read later as its plain value.
FORMATION_KEYS: tuple[str, ...] = ("texture", "register_slice", "metre_exclude")


def project_formation_keys(*, merged: Mapping, formation: str | None, source: str) -> dict:
    """*merged* with every per-formation key replaced by *formation*'s entry; refused where the map has no entry for
    it, or where a map meets a piece that names no consort (no formation to project on)."""
    out: dict = dict(merged)
    for key in FORMATION_KEYS:
        value: object = merged.get(key)
        if not isinstance(value, Mapping):
            continue
        assert formation is not None and formation in value, (
            f"{source}: `{key}` is written per formation ({sorted(value)}), but the piece composes on formation "
            f"{formation!r} -- name a consort whose formation the genre covers, or add its entry")
        out[key] = value[formation]
    return out
