"""The texture preset's HAND-OFF key (docs/Tier3_Design/figure_memory.md S5): `handoffs`, parsed and refused here --
the one home of its rules -- for `planner.texture_preset_load` (split from it up front, M008; G42).

`handoffs` is the palette of marks the plan may stamp and its policy, held to the realisability table: a spun plan
GUARANTEES no mark yet, so `echo` (marked by cell identity, never forced) is reportable only and `entry` and `yield`
are refused until their producers exist. Nothing has a default (L031).
"""
from common.artefact_gates import exact_keys
from common.constants_texture import (
    HANDOFF_MARK_ECHO,
    HANDOFF_MARK_ENTRY,
    HANDOFF_MARK_YIELD,
    HANDOFF_MARKS,
)
from common.domain_texture_preset import HandoffPolicy

_REPORT, _HARD = "report", "hard"
# N=2 hand-off marks are `report` (nvoice_parts.md S4.3): the pre-core genres' plans are not re-planned for them.
_REPORT_ONLY_VOICES: int = 2
# The formations a `report` may cover: the pre-core genres' own, every formation `data/formations/` holds today
# (nvoice_parts.md S4.2; `turns.every_part` will name them from T1). A report bound to any other formation -- a new
# one, whose marks are `hard` -- is refused by name.
_REPORT_FORMATIONS: frozenset[str] = frozenset({"keyboard_2", "keyboard_3_rh", "keyboard_4_rh", "trio_3", "duo_2",
                                                "one_player_2", "obbligato_1", "solo_1"})
# The realisability table (figure_memory.md S5): the policies a spun plan can honour each mark under, and why not.
_REALISABLE: dict[str, tuple[frozenset[str], str]] = {
    HANDOFF_MARK_ECHO: (frozenset({_REPORT}), "`echo` is REPORTABLE ONLY: the plan marks it by cell identity and "
                                              "no producer forces it, so a hard policy cannot guarantee it"),
    HANDOFF_MARK_ENTRY: (frozenset(), "`entry` is refused on a spun preset until T1's PresenceRest plans the rest"),
    HANDOFF_MARK_YIELD: (frozenset(), "`yield` is refused until a texture plan guarantees the outgoing hold"),
}
assert set(_REALISABLE) == HANDOFF_MARKS, f"the realisability table must row every mark of {sorted(HANDOFF_MARKS)}"


def handoffs(*, raw: object, voice_count: int, source: str) -> HandoffPolicy:
    """The hand-off palette and its policy, held to the realisability table (S5's must-rejects)."""
    block: dict = exact_keys(raw=raw, keys=frozenset({"palette", "marks"}), source=source)
    palette: object = block["palette"]
    assert isinstance(palette, list) and palette and all(isinstance(m, str) and m in HANDOFF_MARKS for m in palette) \
        and len(set(palette)) == len(palette), (
        f"{source}: palette must list distinct marks of {sorted(HANDOFF_MARKS)}, got {palette!r}")
    marks: dict = exact_keys(raw=block["marks"], keys=frozenset({"mode", "formations", "provenance"}),
                             source=f"{source} marks")
    mode: object = marks["mode"]
    assert mode in (_REPORT, _HARD) and (mode == _REPORT or voice_count != _REPORT_ONLY_VOICES), (
        f"{source}: marks mode {mode!r} must be {_REPORT!r} at N={_REPORT_ONLY_VOICES} ({_HARD!r} from N=3)")
    for mark in palette:
        assert mode in _REALISABLE[mark][0], f"{source}: {_REALISABLE[mark][1]} (mode {mode!r})"
    formations: object = marks["formations"]
    assert isinstance(formations, list) and formations and all(
        isinstance(f, str) and f in _REPORT_FORMATIONS for f in formations) and len(set(formations)) == len(formations), (
        f"{source}: formations {formations!r} must be distinct formations of {sorted(_REPORT_FORMATIONS)}")
    assert isinstance(marks["provenance"], str) and marks["provenance"].strip(), (
        f"{source}: a {mode} policy names its provenance, got {marks['provenance']!r}")
    return HandoffPolicy(palette=tuple(palette), mode=mode, formations=tuple(formations),
                         provenance=marks["provenance"].strip())
