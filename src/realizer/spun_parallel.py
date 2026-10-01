"""The spun_parallel figuration family: the spun cell as a lead figure SHADOWED in parallel 6ths --
the descending parallel-sixth sequence idiom (elaboration_rhetoric.md #3, textural contrast).

A real fortspinnung does not run one texture throughout; it reserves LOCKED parallel 3rds/6ths/10ths
for descending-fifths SEQUENCES and pre-cadential intensification (corpus: BWV925 bars 12-17, BWV928
bars 19-23), a highlight against the free-counterpoint / melody+accompaniment base. This family
supplies that highlight for a device the schedule routes here (the sequence devices).

The second voice shadows the figure a diatonic 6th on the support's side (below when the figure leads
high, above when it leads low), striking at HALF the running figure's density -- every other figure
note (operator ear 2026-07-19: shadowing every note was "too much parallel rhythm"; the corpus
deploys parallel 6ths as a highlight, not a dense wall). Half the figure's OWN grain, not an absolute
8th: a 16th figure strikes the 8th grid as before, but a coarser 8th-note figure (a D.sequence
rosalia) is thinned to the quarter grid rather than doubled note-for-note (operator ear 2026-08-24:
bars 45-47 "ugly parallel motion", the absolute-8th rule having doubled every note of an 8th-figure
bar). A diatonic 6th is ALWAYS imperfect (a minor or major 6th, 8-9 semitones), so the two voices
form parallel 6ths with NO parallel perfects by construction -- parallel-clean like the chordal
family's root+third, needing no veto (D013/L017). Each shadow note is co-incident with its figure
note (its own short duration, no sustain), so the lines never cross whatever the figure does between
the strikes. Everything else (seating, cell tiling,
carrier-swap, spelling, range guard) is shared with the other spun families (A007); only the second voice differs.
The lead figure OPENS ON THE ROOT (the span frame's `opens_on_root`, which fill 1 sets), not the third an
ordinary upper figure opens on: shadowed a 6th below, a root-opening lead spells a FIRST-INVERSION 6th so the ROOT
sounds -- the {3rd,5th} pair a third-opening lead+shadow spells leaves it unstated (#0329). Determinism (A005): a pure
function of the figure and the grid; no RNG.

The family as per-onset functions (docs/Tier3_Design/figure_memory.md S6): ``shadow_onsets``, ``shadow_onset``,
``shadow_candidates`` (the locked sixth: one), ``shadow_ordered``, ``ShadowState`` with ``shadow_start`` /
``shadow_advance``, and the window step over them, ``spin_bar_parallel``, which fill 2 takes as the shadow's FIXED
layer (`planner.spun_line_families`): G is the whole line, never vetoed (S4.2, S4.3).
"""
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.constants import CHROMATIC_RAISE_SEMITONES, DIATONIC_DEGREE_COUNT
from common.domain_line_plan import RawNote
from register.skeleton import PosMidi
from realizer.spun_weave import figure_position
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import spun_onset

# A diatonic 6th = 5 diatonic steps between the parallel voices. A diatonic 6th is always a minor or
# major 6th (never a perfect), so a figure shadowed a diatonic 6th away moves in parallel IMPERFECT
# 6ths -- clean by construction, exactly as the chordal family pairs a root with its third.
_SIXTH: int = 5
# The emission spelling pass (grid_harmony_spelling.spell_line) raises a note a SEMITONE when its pc
# is in its slot's raised-natural set (an applied-dominant leading tone), AFTER this seat has placed
# it -- so a shadow note seated on the instrument ceiling whose pc is raised would overshoot the
# compass by one (the spun_parallel crash: the shadow, unlike the figure voice's summit_headroom
# #0207, reserved none). Reserve exactly this raise so such a note re-octaves down instead. The
# constant is now CHROMATIC_RAISE_SEMITONES in common.constants_figuration (register_authority S10
# L002 promotion) -- one value shared with the register frame's window reserve.
# The parallel companion strikes at HALF the figure's OWN onset density -- every other figure note --
# so the parallel is a lighter highlight, not a wall (operator ear 2026-07-19: shadowing every note
# was "too much parallel rhythm"). This is the figure's grain doubled, NOT an absolute 8th: a 16th
# figure still strikes the 8th grid (byte-identical), but a coarser figure -- an 8th-note sequence bar
# like a D.sequence rosalia -- is thinned to the quarter grid rather than shadowed note-for-note. The
# absolute-8th rule doubled every note of such a bar (operator ear 2026-08-24: bars 45-47 "ugly
# parallel motion, not idiomatic"), because the density mitigation had assumed a 16th figure.
_SHADOW_DENSITY_DIVISOR: int = 2


def _shadow_period(fig_notes: list["RawNote"]) -> Fraction:
    """The onset spacing the shadow strikes on: the figure's own grain doubled, so the shadow is HALF
    the figure's density at any subdivision. Grain is the smallest gap between consecutive DISTINCT
    figure onsets; a bar with fewer than two onsets has no grain, and every note is struck (period 0)."""
    onsets: list[Fraction] = sorted({n[0] for n in fig_notes})
    if len(onsets) < 2:
        return Fraction(0)
    grain: Fraction = min(b - a for a, b in zip(onsets, onsets[1:]))
    return grain * _SHADOW_DENSITY_DIVISOR


def _on_shadow_grid(onset: Fraction, base: Fraction, period: Fraction) -> bool:
    """Whether *onset* is a shadow strike: bar-relative to *base* (the bar's first figure onset) so the
    phase is stable however the bar is seated. Period 0 (a one-note bar) strikes every note."""
    return period == 0 or (onset - base) % period == 0  # lawcheck: L028 modulo of whole-note onsets by a whole-note period, one time unit


def _seam_shift(
    *, first_pos: int, prev_pos: "int | None", prev_midi: "int | None",
    inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> int:
    """Whole DIATONIC OCTAVES to shift this bar's whole shadow so it continues the line it is
    joining, rather than landing wherever the figure happens to be.

    The shadow does not choose a pitch -- it tracks the figure at a locked 6th -- so it carried no
    voice-leading state at all, and at a SPAN SEAM its first note started from the new span's
    figure with no reference to the previous span's close. Measured: four of eighteen sweep pieces
    leapt 25-26 semitones into a `spun_parallel` span -- a jagged register discontinuity. The shift
    joins the shadow to the nearest octave of the line it continues. The shift is chosen ONCE per
    bar and applied to every note in it, so the shadow's contour
    inside the bar is untouched -- it follows the figure exactly as before, an octave elsewhere.

    Reference point: the previous shadow note within the span, else the previous SPAN's closing
    second-voice note (the seam carry, finding 0177). With neither -- the piece's first shadow bar
    -- there is nothing to join and the shift is zero."""
    anchor: "int | None" = (
        pos_midi(prev_pos) if prev_pos is not None else prev_midi)
    if anchor is None:
        return 0
    best: int = 0
    for octaves in (-2, -1, 0, 1, 2):
        m: int = pos_midi(first_pos + 7 * octaves)
        if m < inst_low or m > inst_high:
            continue
        if abs(m - anchor) < abs(pos_midi(first_pos + 7 * best) - anchor):
            best = octaves
    return best


def _seat_shadow(
    *, pos: int, fig_midi: int, fig_is_upper: bool, inst_low: int, ceiling: int,
    pos_midi: PosMidi,
) -> int:
    """Re-octave the shadow position into compass, then onto its own SIDE of the concurrent figure
    note (L004). The per-bar seam shift is an octave count applied to every note, so where the
    figure DROPS it can flip the 6th-below into a 3rd-ABOVE and cross (Bb/22 b22: shadow F4 over
    soprano D4). The interval class (6th <-> 3rd) is preserved; a note already in compass and
    on-side is untouched, so the seam shift stands wherever it already sits right."""
    while pos_midi(pos) < inst_low:                     # up into compass
        pos += 7
    while pos_midi(pos) > ceiling:                       # down into compass
        pos -= 7
    while fig_is_upper and pos_midi(pos) >= fig_midi and pos_midi(pos - 7) >= inst_low:
        pos -= 7                                         # shadow below the figure it leads high
    while not fig_is_upper and pos_midi(pos) <= fig_midi and pos_midi(pos + 7) <= ceiling:
        pos += 7                                         # shadow above the figure it leads low
    return pos


@dataclass(frozen=True)
class ShadowState:
    """The shadow's state: its previous position (None at a span start) and the window's SEAM SHIFT, whole diatonic
    octaves (in positions) chosen once at the window's start (`_seam_shift`) and applied to every note in it."""
    prev_pos: "int | None"
    shift: int


def _struck(window: SpunWindow) -> list[RawNote]:
    """The figure notes the shadow partners: every other one, half the figure's own grain (`_shadow_period`), on a
    grid phased from the window's first figure onset; the off-grid notes run un-shadowed, so the parallel is
    lighter."""
    notes = window.runner_notes
    period: Fraction = _shadow_period(list(notes))
    base: Fraction = min((n[0] for n in notes), default=Fraction(0))
    return [n for n in notes if _on_shadow_grid(n[0], base, period)]


def shadow_onsets(window: SpunWindow) -> list[Fraction]:
    """The shadow's onsets: one per struck figure note, at its attack."""
    return [n[0] for n in _struck(window)]


def shadow_onset(window: SpunWindow, j: int, onsets: Sequence[Fraction]) -> SpunOnset:
    """Struck note *j*'s onset context: the shadow note is co-incident with its figure note, its own duration."""
    return spun_onset(window=window, j=j, onsets=onsets, end=onsets[j] + _struck(window)[j][1])


def shadow_candidates(onset: SpunOnset) -> list[int]:
    """The locked sixth of struck note *j*: its diatonic position a 6th on the shadow's side, before the window's seam
    shift and the compass/side seat -- one candidate, so the shadow has no choice to rank and nothing to veto."""
    window = onset.window
    _o, _d, midi, degree = _struck(window)[onset.j]
    sign: int = -1 if window.runner_above else 1
    return [figure_position(midi=midi, degree=degree, pos_midi=window.seat.pos_midi) + sign * _SIXTH]


def shadow_ordered(onset: SpunOnset, state: ShadowState) -> list[int]:
    """The shadow's one note at *onset*: the locked sixth shifted by the window's seam shift, then seated into the
    compass and onto its own side of its figure note (`_seat_shadow`). A diatonic octave (+-7 positions) preserves
    the pc, so whether emission will raise the note is fixed here: a raised pc's ceiling reserves the raise's
    semitone, so a shadow seated on the compass top re-octaves down instead of overshooting it. It is therefore no
    ranking of `shadow_candidates` (the seam shift is state, the candidate state-free), which is why the line plan
    holds the shadow as a FIXED layer, never a kernel adapter (planner.spun_line_families; figure_memory.md S4.3)."""
    window, seat = onset.window, onset.window.seat
    pos: int = shadow_candidates(onset)[0] + state.shift
    ceiling: int = seat.compass[1] - (
        CHROMATIC_RAISE_SEMITONES if (seat.pos_midi(pos) % 12) in window.chord.raised_pcs else 0)  # lawcheck: L028 pitch-class wrap
    return [_seat_shadow(
        pos=pos, fig_midi=_struck(window)[onset.j][2], fig_is_upper=window.runner_above, inst_low=seat.compass[0],
        ceiling=ceiling, pos_midi=seat.pos_midi)]


def shadow_start(window: SpunWindow, prev_pos: "int | None") -> ShadowState:
    """The shadow's state at *window*'s start: *prev_pos* (None at a span start) and the window's seam shift, which
    joins the first struck note's sixth to the line it continues -- the previous shadow note within the span, else
    the second voice's own last note across the seam (``prev_second``, the part's seed; figure_memory.md A.0 R22).
    The shadow strikes the figure's own grain, so its window carries no peer's rhythm (`SpunWindow.peer` None, S6)."""
    assert window.peer is None, (
        f"window {window.key}: the parallel shadow was handed the moving peer's rhythm ({window.peer}) -- only the "
        f"dialogue binds one (spun_dialogue.peer_window), so this window was built for another family")
    struck: list[RawNote] = _struck(window)
    assert struck, f"window {window.key}: a parallel-shadow window has no on-grid figure note to shadow"
    sign: int = -1 if window.runner_above else 1
    seat = window.seat
    shift: int = DIATONIC_DEGREE_COUNT * _seam_shift(
        first_pos=figure_position(midi=struck[0][2], degree=struck[0][3], pos_midi=seat.pos_midi) + sign * _SIXTH,
        prev_pos=prev_pos, prev_midi=window.prev_second[-1].pitch if window.prev_second else None,
        inst_low=seat.compass[0], inst_high=seat.compass[1], pos_midi=seat.pos_midi)
    return ShadowState(prev_pos=prev_pos, shift=shift)


def shadow_advance(state: ShadowState, onset: SpunOnset, pos: int) -> ShadowState:
    """The state after the shadow sounds *pos*: the position threads on, the window's shift stands."""
    return ShadowState(prev_pos=pos, shift=state.shift)


def spin_bar_parallel(window: SpunWindow, prev_pos: "int | None") -> tuple[list[RawNote], int]:
    """One chord window's parallel-6ths shadow: every-other figure note (half the figure's grain) partnered a
    diatonic 6th on the SUPPORT's side. Below the figure when it leads high, above when it leads low, so the lines
    never cross (L004); each shadow note is co-incident with its figure note (its own duration) so a held shadow can
    never be crossed by the running figure; the shadow re-octaves (still a 6th-class interval, still imperfect) only
    to stay born in the support compass. Returns the notes + the last shadow position.

    Most of the window goes unread, and each omission is a property of this texture rather than an oversight: the
    shadow follows the figure's own rhythm, note for note, so it needs no beat grid; the raised pcs are read only to
    RESERVE CEILING HEADROOM (`shadow_ordered`); and a diatonic 6th is always IMPERFECT, so this family is
    parallel-clean by construction and has nothing for a veto to decide (`prev_runner` unread). ``prev_second`` IS
    consumed, for its closing pitch only: the shadow has no voice-leading state of its own, so at a span seam it
    needs the part's previous note to know which octave it is joining (`_seam_shift`). Without it four of eighteen
    sweep pieces opened a `spun_parallel` span with a jagged 25-26 semitone register jump.

    The walk over the shadow's per-onset functions: its one candidate per onset, never vetoed."""
    onsets: list[Fraction] = shadow_onsets(window)
    state: ShadowState = shadow_start(window, prev_pos)
    pos_midi: PosMidi = window.seat.pos_midi
    notes: list[RawNote] = []
    for j in range(len(onsets)):
        here: SpunOnset = shadow_onset(window, j, onsets)
        (pos,) = shadow_ordered(here, state)
        notes.append((here.onset, here.end - here.onset, pos_midi(pos), (pos % DIATONIC_DEGREE_COUNT) + 1))
        state = shadow_advance(state, here, pos)
    assert state.prev_pos is not None, "a parallel-shadow window has no on-grid figure note to shadow"
    return notes, state.prev_pos
