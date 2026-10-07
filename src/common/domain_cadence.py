# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Cadence and dramaturgic-arc dataclasses (see common.domain facade)."""

from dataclasses import dataclass
from fractions import Fraction

from common.constants_cadence import (CLOSE_MIN_LINES, CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_KEYBOARD_VOICES,
                                      CLOSE_ROW_LANDING_FRAME, CLOSE_ROWS)

# What each row's walk can structurally yield: the landing frame is its two landing voices, the actuator
# voices a reduction to three or more. One entry per row in CLOSE_ROWS -- a new row states its own.
_ROW_YIELDS = {
    CLOSE_ROW_LANDING_FRAME: lambda lines: lines == CLOSE_MIN_LINES,
    CLOSE_ROW_ACTUATOR_VOICES: lambda lines: lines > CLOSE_MIN_LINES,
    CLOSE_ROW_KEYBOARD_VOICES: lambda lines: lines > CLOSE_MIN_LINES,
}
assert set(_ROW_YIELDS) == set(CLOSE_ROWS), f"row_yields states {sorted(_ROW_YIELDS)}, the close rows are {CLOSE_ROWS}"


def row_yields(*, row: str, lines: int) -> bool:
    """Whether the close line-source *row*'s walk can yield a final of *lines* lines (prelude_voices.md S4.9,
    S1.0 C16): the one statement of it, read by the row file's gate and by RetrievedFinal itself."""
    assert row in _ROW_YIELDS, f"{row!r} is not a close line-source row {CLOSE_ROWS}"
    return _ROW_YIELDS[row](lines)


@dataclass(frozen=True)
class RetrievedFinal:
    """A real Bach final drawn from the corpus vocabulary (operator ruling
    2026-08-21): ``voice_count`` of the voices of a movement's closing window,
    kept as absolute MIDI pitches beside the source tonic so a consumer
    transposes by a pitch-class delta and octave-seats the whole gesture as one --
    Bach's own spacing and internal (chromatic) intervals preserved. `lines` runs
    top -> bottom, each a tuple of (onset, duration, midi) in whole-note units,
    onset relative to the gesture start. A two-voice draw has two lines, the
    voices that land the final sonority's top and bottom (#0394); a three-voice
    draw carries an inner voice too. This replaces the stamped clausula for a
    running final. `line_source` is the close line-source row whose walk drew it (S1.0 C16): every
    consumer that seats or floors it reads its row, never its line count. `rebarred_from` is the source
    movement's own metre when the final is a compound close RE-BARRED into the piece's (his ruling (a1),
    `data/cadences/_readme.md`), None for Bach's own window -- a cut shares its native's BWV, so the trace
    names it by both."""
    bwv:            str
    source_tonic_pc: int
    bars:           int   # bars the gesture occupies (the extraction window)
    lines:          tuple[tuple[tuple[Fraction, Fraction, int], ...], ...]
    line_source:    str   # CLOSE_ROWS: the row whose walk drew this final
    rebarred_from:  tuple[int, int] | None = None   # the source metre of a re-barred cut; None: a native

    def __post_init__(self) -> None:
        assert self.line_source in CLOSE_ROWS, (
            f"final {self.bwv}: line_source {self.line_source!r} is not a close line-source row {CLOSE_ROWS}")
        assert row_yields(row=self.line_source, lines=len(self.lines)), (
            f"final {self.bwv}: {len(self.lines)} lines tagged {self.line_source!r} -- the landing frame is two "
            f"lines, the actuator voices three or more; a walk stamps its own row")
        assert self.rebarred_from is None or (len(self.rebarred_from) == 2 and all(
            type(v) is int and v > 0 for v in self.rebarred_from)), (
            f"final {self.bwv}: rebarred_from {self.rebarred_from!r} is a source metre (num, den) or None")

    @property
    def name(self) -> str:
        """The final as the trace names it: its BWV, and its source metre when it is a re-barred cut."""
        cut: str = "" if self.rebarred_from is None else f" re-barred from {self.rebarred_from[0]}/{self.rebarred_from[1]}"
        return f"{self.bwv}{cut}"

    @property
    def hi(self) -> tuple[tuple[Fraction, Fraction, int], ...]:
        """The top line -- the soprano framework (back-compat name)."""
        return self.lines[0]

    @property
    def lo(self) -> tuple[tuple[Fraction, Fraction, int], ...]:
        """The bottom line -- the bass framework (back-compat name)."""
        return self.lines[-1]


@dataclass(frozen=True)
class CadenceSpec:
    bar:          int        # resolution bar, 1-based
    cadence_type: str        # "PAC" | "HC" | "IAC" | "DC" | "PHRYGIAN"
    local_key:    str
    suspension:   str | None # "4-3" | "7-6" | "9-8" | None
    bars:         int        # bars consumed: 2 for PAC/IAC/DC, 1 or 2 for HC/PHRYGIAN
    # part index -> [octave per note in this part's template sequence], keyed soprano line first, bass second: the
    # planner writes the formation's first part, then its foundation; the template renderer reads that order.
    octaves:      dict[int, list[int]]
    template:     str | None = None     # template name; None = type default (CADENCE_TEMPLATE_FOR_TYPE)
    # Canonical cadence policy provenance (finding #0071). Defaulted so isolated
    # renderer fixtures/tools can build a spec without the policy layer.
    slot:         str | None = None             # structural slot it fills (cadence_policy)
    strength:     int | None = None             # target strength 1-5 (legacy; superseded by weight)
    tells:        tuple[str, ...] = ()           # period ornaments it carries
    # Cadence-redesign family provenance (cadence_redesign.md sec 6-7). The final is a
    # FAMILY drawn by the planner (cadence_select) and recorded here; the renderer is a
    # pure function of these fields (no render-time RNG, A005).
    weight:        str | None = None            # comma | light | full | grand (the GESTURE breadth)
    soprano_close: str | None = None            # neighbour | turn | descent | grand | tenth
    voicing:       str | None = None            # octave | tenth (the 2-voice final sonority)
    third_quality: str | None = None            # major | minor -- the Picardy draw (minor tenths)
    # A running final draws a REAL Bach gesture instead of a stamped clausula
    # (operator ruling 2026-08-21). When set, the renderer takes the retrieved
    # path and ignores template/octaves/soprano_close above.
    retrieved:     "RetrievedFinal | None" = None
    # The register close handover (register_authority.md S4.5, S5): the frame's
    # per-voice gather target (SOUNDING-CENTRE MIDI, part-index keys) -- the
    # corpus close register the retrieved final is seated toward, so the ending
    # is an idiomatic drop from the body rather than a plummet to the compass
    # floor. Stamped by attach_register_plan for every genre that declares a
    # `register_slice` (today invention, prelude and praeludium) whose frame's
    # gather covers every seated voice (S1.0 C17). None wherever no frame was drawn --
    # every other genre, sinfonia and duetto included, and the canon's degenerate
    # path -- where the retrieved renderer keeps the finding-0316 compass-floor seat.
    gather_target: "dict[int, int] | None" = None
    # The BODY's own floor, as the plan states it: the lowest per-bar window the solved register
    # script gives the FOUNDATION over the body's bars (#0417; the formation's foundation since the
    # parts core's K6, S39 -- the lower voice at every formation). It is the bound Bach honours and
    # the frame does NOT carry -- `gather` is a CENTRE-relative marginal (the close bar's centre
    # against the body bars' mean, `mine_register_m5.VoiceM5.final_rel_home`), and a marginal
    # cannot reproduce a joint fact: our close landed on the mined gather target and still spoke
    # sixteen semitones under a floor the body had held for thirty-six bars. Over 82 two-voice
    # Bach movements the close's lowest note sits a median ONE SEMITONE ABOVE the body's floor and
    # goes under it at all in ten, by at most seven (`tools/probe_close_floor.py`). So it is a
    # WINDOW the seat is chosen inside, never a second target competing with the gather.
    # Stamped by `attach_register_plan` beside `gather_target`, for a RETRIEVED final only (the
    # template close is floored by its own planner, cadence_planner_octaves). None wherever no
    # script was solved -- every genre with no `register_slice`, duetto and sinfonia included --
    # where the seat keeps the compass-only window it had.
    body_floor:    "int | None" = None

@dataclass(frozen=True)
class DramaturgicArc:
    climax_bar:          int
    tension_curve:       list[float]  # one per bar, 0.0-1.0; index 0 = bar 1
    register_apex:       dict[int, int]  # per-voice MIDI pitch apex, keyed by voice index
