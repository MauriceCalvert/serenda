"""The texture preset's HAND-OFF key (docs/Tier3_Design/figure_memory.md S5): `handoffs`, parsed and refused here --
the one home of its rules -- for `planner.texture_preset_load` (split from it up front, M008; G42).

`handoffs` is the palette of marks the plan may stamp and a policy PER MARK (`marks.modes`, stage KB3.3,
`output/nvoice_parts/kb3/design_kb33.md`), held to the realisability table: `yield` is refused (the texture that
seated it, KB3.3's `texture_yield`, went with KB3's dark code 2026-10-07); `echo` (marked by cell identity, never
forced) is reportable only; `entry` is refused until its producer exists. A preset whose marks are all `report` covers
the pre-core formations; one with a `hard` mark covers the new ones. Nothing has a default (L031).
"""
from common.artefact_gates import exact_keys
from common.constants_texture import (
    HANDOFF_MARK_ECHO,
    HANDOFF_MARK_ENTRY,
    HANDOFF_MARK_YIELD,
    HANDOFF_MARKS,
    HANDOFF_MODE_HARD,
    HANDOFF_MODE_REPORT,
)
from common.domain_texture_preset import HandoffPolicy

_REPORT, _HARD = HANDOFF_MODE_REPORT, HANDOFF_MODE_HARD
# N=2 hand-off marks are `report` (nvoice_parts.md S4.3): the pre-core genres' plans are not re-planned for them.
_REPORT_ONLY_VOICES: int = 2
# The formations a `report` policy may cover: the pre-core genres' own, every formation `data/formations/` held before
# the new ones (nvoice_parts.md S4.2). A report bound to any other formation is refused by name.
_REPORT_FORMATIONS: frozenset[str] = frozenset({"keyboard_2", "keyboard_3_rh", "keyboard_4_rh", "trio_3", "duo_2",
                                                "one_player_2", "obbligato_1", "solo_1"})
# The realisability table (figure_memory.md S5; KB3.3): the policies a spun plan can honour each mark under, and why not.
_REALISABLE: dict[str, tuple[frozenset[str], str]] = {
    HANDOFF_MARK_ECHO: (frozenset({_REPORT}), "`echo` is REPORTABLE ONLY: the plan marks it by cell identity and "
                                              "no producer forces it, so a hard policy cannot guarantee it"),
    HANDOFF_MARK_ENTRY: (frozenset(), "`entry` is refused on a spun preset until T1's PresenceRest plans the rest"),
    HANDOFF_MARK_YIELD: (frozenset(), "`yield` is refused on a spun preset: the texture that seated it went with "
                                      "KB3 (WONTFIX 2026-10-06, deleted 2026-10-07)"),
}
assert set(_REALISABLE) == HANDOFF_MARKS, f"the realisability table must row every mark of {sorted(HANDOFF_MARKS)}"


def handoffs(*, raw: object, voice_count: int, source: str) -> HandoffPolicy:
    """The hand-off palette and its policy per mark, held to the realisability table (S5's must-rejects)."""
    block: dict = exact_keys(raw=raw, keys=frozenset({"palette", "marks"}), source=source)
    palette: object = block["palette"]
    assert isinstance(palette, list) and palette and all(isinstance(m, str) and m in HANDOFF_MARKS for m in palette) \
        and len(set(palette)) == len(palette), (
        f"{source}: palette must list distinct marks of {sorted(HANDOFF_MARKS)}, got {palette!r}")
    marks: dict = exact_keys(raw=block["marks"], keys=frozenset({"modes", "formations", "provenance"}),
                             source=f"{source} marks")
    modes: dict = exact_keys(raw=marks["modes"], keys=frozenset(palette), source=f"{source} marks modes")
    for mark, mode in modes.items():
        assert mode in (_REPORT, _HARD) and (mode == _REPORT or voice_count != _REPORT_ONLY_VOICES), (
            f"{source}: mark {mark!r} mode {mode!r} must be {_REPORT!r} at N={_REPORT_ONLY_VOICES} "
            f"({_HARD!r} from N=3)")
        assert mode in _REALISABLE[mark][0], f"{source}: {_REALISABLE[mark][1]} (mode {mode!r})"
    formations: object = marks["formations"]
    assert isinstance(formations, list) and formations and all(
        isinstance(f, str) and f in _REPORT_FORMATIONS for f in formations) and (
        len(set(formations)) == len(formations)), (
        f"{source}: formations {formations!r} must be distinct formations of {sorted(_REPORT_FORMATIONS)} (no mark is "
        f"realisable as `hard` on a spun preset)")
    assert isinstance(marks["provenance"], str) and marks["provenance"].strip(), (
        f"{source}: a policy names its provenance, got {marks['provenance']!r}")
    return HandoffPolicy(palette=tuple(palette), modes=tuple((m, modes[m]) for m in palette),
                         formations=tuple(formations), provenance=marks["provenance"].strip())
