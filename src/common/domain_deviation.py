"""The CLOSED vocabulary of plan-fidelity deviations (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S3, check K2).

Every difference between what a woven plan states and what its notes sound is either absent (the plan sounds), or one
member of ``Deviation`` -- never free text. Each member has exactly one STATUS: ``Lawful`` (a ruling cites it, dated,
with an existing path), ``Unlawful`` (the producer named in ``refused_by`` refuses it at source) or ``Pending`` (the
ruling ``R<n>`` of the spec's S11, owed by the operator). A record row asserts its reason is a member at construction,
and the fidelity checks classify every breach by this table: lawful is traced and passes, pending is traced as a
BREACH and its tests are strict xfails naming the ruling, unlawful is a breach whatever is recorded.
"""
import re
from dataclasses import dataclass
from enum import StrEnum

# The rulings the spec owes (S11). A Pending status names one of these; K2 refuses any other.
RULINGS_OWED: frozenset[str] = frozenset(f"R{n}" for n in range(1, 24))
_CITATION: re.Pattern[str] = re.compile(r"(?P<date>20\d\d-\d\d-\d\d).*?`(?P<path>[^`]+)`")


class Deviation(StrEnum):
    """One kind of difference between plan and sound (spec S3's table, one member per row)."""
    TONAL_HEAD_REAL = "tonal_head_real"
    PERFORATION = "perforation"
    LIFT = "lift"
    SILENCE_CUT = "silence_cut"
    SILENCE_DROP = "silence_drop"
    RAISE_SUPPRESSED = "raise_suppressed"
    CLIP = "clip"
    ENTRY_BREATH = "entry_breath"
    DISPLACEMENT = "displacement"
    TONAL_ANSWER_FICTA = "tonal_answer_ficta"
    PACE = "pace"
    BREATH_SHORT = "breath_short"
    FREE_REST = "free_rest"
    DEVICE_SUBSTITUTED = "device_substituted"
    LEVEL_SUBSTITUTED = "level_substituted"
    CLIP_THEMATIC = "clip_thematic"
    FRAGEN_CUT_THEMATIC = "fragen_cut_thematic"
    EPISODE_EMPTY = "episode_empty"
    DELAY_RECHOSEN = "delay_rechosen"
    HEAD_STRETTO = "head_stretto"
    START_OFFSET_IGNORED = "start_offset_ignored"
    ABOVE_APEX_HOME = "above_apex_home"
    SUPPORT_REST = "support_rest"
    THIRDLESS_I = "thirdless_i"
    LIFT_THEMATIC = "lift_thematic"
    BREATH_DELETE = "breath_delete"
    PLAN_PAIR_RESIDUE = "plan_pair_residue"
    UNREAD_EPISODE_PAIR = "unread_episode_pair"
    STRETTO_PARTS_FIXED = "stretto_parts_fixed"
    FRAGEN_CUT = "fragen_cut"
    INVERSION_UNCERTIFIED = "inversion_uncertified"
    SLOT_RAISE_DROPPED = "slot_raise_dropped"
    LEADING_TONE_DROPPED = "leading_tone_dropped"
    HOME_MEDIAN_OUTSIDE = "home_median_outside"
    HALF_BAR_FLOOR = "half_bar_floor"
    ROOT_PIN_SUPERSEDED = "root_pin_superseded"


@dataclass(frozen=True)
class Lawful:
    """A deviation a ruling admits: ``citation`` names its date and, in backticks, the path that records it."""
    citation: str

    def __post_init__(self) -> None:
        assert _CITATION.search(self.citation), (
            f"a lawful deviation cites a dated ruling and its `path`, got {self.citation!r}")

    @property
    def path(self) -> str:
        found = _CITATION.search(self.citation)
        assert found is not None
        return found.group("path")


@dataclass(frozen=True)
class Unlawful:
    """A deviation no ruling admits: ``refused_by`` names the producer function that refuses it at source."""
    refused_by: str


@dataclass(frozen=True)
class Pending:
    """A deviation awaiting the operator's ruling ``ruling`` (spec S11)."""
    ruling: str

    def __post_init__(self) -> None:
        assert self.ruling in RULINGS_OWED, f"a pending deviation names a ruling the spec owes, got {self.ruling!r}"


Status = Lawful | Unlawful | Pending
_R21: str = "; confirmed by his R21 2026-10-05, `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S11"
DEVIATION_STATUS: dict[Deviation, Status] = {
    Deviation.TONAL_HEAD_REAL: Lawful("operator 2026-09-22, `docs/Tier3_Design/weaver_design/weaver_algorithm.md` "
                                      "S2.5.1 (the shelved tonal head)"),
    Deviation.PERFORATION: Lawful("operator 2026-08-31, `src/weave/weave_realise.py` (_warn_perforations)"),
    Deviation.LIFT: Lawful("operator 2026-08-31 (B1 -> B2), `src/weave/weaver.py` (_demud)"),
    Deviation.SILENCE_CUT: Lawful("T1d.2e 2026-10-02, `docs/Tier3_Design/nvoice_parts.md` S4.7 (the producer leaves "
                                  "the window silent)"),
    Deviation.SILENCE_DROP: Lawful("T1d.2e 2026-10-02, `docs/Tier3_Design/nvoice_parts.md` S4.7"),
    Deviation.RAISE_SUPPRESSED: Lawful("v1.3 item 4 2026-06-11, OD-3 'suppress', "
                                       "`src/theory/grid_harmony_spelling.py` (spell_lines)"),
    Deviation.CLIP: Lawful("design nvoice_weave_realizer Step 4 2026-08-31, `src/weave/weave_rest_pass.py`" + _R21),
    Deviation.ENTRY_BREATH: Lawful("2026-08-31, `src/weave/weaver_key.py` (entry_breaths)" + _R21),
    Deviation.DISPLACEMENT: Lawful("2026-08-30, `src/weave/weave_displace.py` (the Displacement table)" + _R21),
    Deviation.TONAL_ANSWER_FICTA: Unlawful("weave_entry.level_feasible (operator 2026-10-10: a level is feasible only "
                                           "clean as written; the one-note repair search is removed, S4gg)"),
    Deviation.PACE: Lawful("O.1b 2026-10-02, `src/weave/weave_complex.py` (pace_for)" + _R21),
    Deviation.BREATH_SHORT: Lawful("2026-07-22, `src/playability/breath.py` (the wind breath unit)" + _R21),
    Deviation.FREE_REST: Lawful("fugue4 W-1 2026-10-02, `src/weave/weave_free.py` (the free part rests a half bar where no "
                                "lawful tone exists)" + _R21),
    Deviation.DEVICE_SUBSTITUTED: Unlawful("weaver_station.entry_candidates (a device station yields its device or "
                                           "nothing: his R1, 2026-10-05)"),
    Deviation.LEVEL_SUBSTITUTED: Unlawful("weaver_station._levels (R4 CONFLICT: L021 against _SUBSTITUTE_DELTAS)"),
    Deviation.CLIP_THEMATIC: Unlawful("weave_rest_pass._division_keys (never a subject, stamp or FRAGEN note)"),
    Deviation.FRAGEN_CUT_THEMATIC: Unlawful("no producer cuts a FRAGEN note any more (the FRAGEN pass is deleted, "
                                            "design_fortspinnung.md S8.14); the fidelity checkers still read the kind "
                                            "and a full subject or a stamp is never cut"),
    Deviation.EPISODE_EMPTY: Unlawful("weave_realise.realise_notes (a PLAN-EMPTY walked episode is asserted, never "
                                      "answered by a substitute: fallbacks are illegal, 2026-10-05)"),
    Deviation.DELAY_RECHOSEN: Unlawful("weaver_station_stretto.planned_stretto_candidates (the planned stretto or none: his R2, 2026-10-05)"),
    Deviation.HEAD_STRETTO: Unlawful("weaver_station_stretto.planned_stretto_candidates (the planned stretto or none: his R3, 2026-10-05)"),
    Deviation.START_OFFSET_IGNORED: Unlawful("entry_planner_spans._append_development_entries (a woven plan carries no "
                                             "start_offset, overhang or carry: his R5, 2026-10-05)"),
    Deviation.ABOVE_APEX_HOME: Lawful("operator 2026-10-05 R6 (apex_above is a soft guide), `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S11"),
    Deviation.SUPPORT_REST: Pending("R7"),
    Deviation.THIRDLESS_I: Unlawful("weave_stamp.stamp_candidates (a PAC's I keeps its third: his R7, 2026-10-05)"),
    Deviation.LIFT_THEMATIC: Unlawful("weaver._demud (never a full subject or a stamp note: his R8, 2026-10-05)"),
    Deviation.BREATH_DELETE: Unlawful("breath._breath_at (a run with nothing to breathe on is not breathed: his R9, "
                                      "2026-10-06)"),
    Deviation.PLAN_PAIR_RESIDUE: Unlawful("driver_weave.plannable (every subject is planned and certified on its "
                                          "own plan, and the one taken plays it: his R17, 2026-10-05)"),
    Deviation.UNREAD_EPISODE_PAIR: Pending("R18"),
    Deviation.STRETTO_PARTS_FIXED: Unlawful("weaver_station_stretto.planned_stretto_candidates (the planned stretto or none: his R19, 2026-10-05)"),
    Deviation.FRAGEN_CUT: Pending("R20"),
    Deviation.INVERSION_UNCERTIFIED: Lawful("operator 2026-10-05 R22 (any axis that fits, the plain "
                                            "countersubjects), `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S11"),
    Deviation.SLOT_RAISE_DROPPED: Pending("R15"),   # every dropped raise but a minor dominant's leading tone
    Deviation.HOME_MEDIAN_OUTSIDE: Unlawful("weave_realise.realise_notes (a drawn part's body median stays inside its "
                                            "home window: his R16, 2026-10-05; weave_home_median)"),
    Deviation.LEADING_TONE_DROPPED: Unlawful("weave_window_faults.added_faults (a minor D slot sounds its leading tone: "
                                             "his R23, 2026-10-05; weave_leading_tone)"),
    Deviation.HALF_BAR_FLOOR: Pending("R13"),
    Deviation.ROOT_PIN_SUPERSEDED: Pending("R14"),
}
assert set(DEVIATION_STATUS) == set(Deviation), (
    f"every deviation has exactly one status; missing {sorted(set(Deviation) - set(DEVIATION_STATUS))}")
