"""rondo_perpetuo support -- the arc's constants and the pure per-bar decision helpers.

Split out of rondo_perpetuo_model (M008): the register/texture/rhythm arc decisions (octave per bar,
whole-vs-cell, breath bars, gait, shape dealing, uniqueness) and the whole-subject transform
vocabulary. No dependency on the model or the span builders -- pure functions of (bar index, regions,
cell), so they read and test as a unit.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from common.constants import _ROOT
from common.domain import GestureCell
from planner.cell_transforms import augment_cell, can_augment, invert_cell, retrograde_cell, step_run
from planner.derivation_scheduler import DerivationRegions
from planner.material_ledger import LedgerEntry

# The operator-pinned subject (a DCP prize, committed under data/) and its segmentation: cell A =
# the first 6 notes, cell B = the rest.
_SUBJECT_PATH: Path = _ROOT / "data" / "subjects" / "prize_C_3_415.yaml"
_HEAD_NOTES: int = 6
# A comfortable virtuoso body: presentation + derivation body (>= 12) + close.
_DEFAULT_TOTAL_BARS: int = 26
# The derivation ledger's mined floor (derivation_regions asserts >= 12 body bars).
_LEDGER_FLOOR_BARS: int = 12
# THE PRESENTATION degrees (operator 2026-08-19: "start with the full subject, a few bars of
# transforms, THEN a few bars of transformed cells"). Each states the WHOLE subject at octave 0 on
# the given tonic degree; the shape is dealt from the palette IN ORDER per degree (_whole_shape), so
# bar 1 is the plain theme, then its mirror, then its reverse, then the theme on the dominant. The
# SAME per-degree cycle continues into the development, so no later whole-bar photocopies one of these.
_PRESENTATION_DEGREES: tuple[int, ...] = (1, 1, 1, 5)
_PRES_BARS: int = len(_PRESENTATION_DEGREES)
# The whole-subject shapes, dealt in this order per harmonic degree: state first (the plain theme),
# then the classical transforms, then the two scalar runs -- six distinct lines, so up to six
# whole-bars can share a degree with none repeating (no octave-shifted photocopies).
_WHOLE_PALETTE: tuple[str, ...] = (
    "state", "invert", "retrograde", "retro_invert", "run_up", "run_down",
)
_ARC_MAX_OCTAVE: int = 3                        # the register ceiling (realize_subject fits to compass)
# THE RHYTHMIC ARC (operator: 'continuous rhythm modulation'; Bob: 'vary the gait, a dotted idea').
_GAIT_DOTTED: tuple[Fraction, ...] = (Fraction(3, 16), Fraction(1, 16))   # dotted-8th + 16th (lilt)
_GAIT_BUSY: tuple[Fraction, ...] = (Fraction(1, 16),)                     # even 16ths (drive)


def _transform(*, kind: str, cell: GestureCell) -> GestureCell:
    """Apply a named whole-subject transform. Only rhythm-preserving figures live here so every
    whole-bar statement stays a FULL bar (16/16) -- augmentation (2 bars) / diminution (half a bar)
    would leave a rest and belong to the ledger's coda drive, not the theme statement. Six distinct
    shapes -- the classical four plus the subject rhythm carried by an ascending / descending scale --
    so up to six whole-bars can sit at ONE harmonic degree without any two being the same line (and so
    an octave-shifted restatement is a genuine transformation, never a photocopy)."""
    if kind == "state":
        return cell
    if kind == "invert":
        return invert_cell(cell=cell)
    if kind == "retrograde":
        return retrograde_cell(cell=cell)
    if kind == "retro_invert":
        return retrograde_cell(cell=invert_cell(cell=cell))
    if kind == "run_up":
        return step_run(cell=cell, direction=1)
    if kind == "run_down":
        return step_run(cell=cell, direction=-1)
    assert False, f"unknown whole-subject transform {kind!r}"


def _cell(pitch_levels: list[int], durations: list[Fraction]) -> GestureCell:
    """A GestureCell from cumulative diatonic pitch-levels (intervals = consecutive differences)
    and the coupled per-note durations."""
    intervals: tuple[int, ...] = tuple(
        pitch_levels[i + 1] - pitch_levels[i] for i in range(len(pitch_levels) - 1)
    )
    return GestureCell(intervals=intervals, durations=tuple(durations))


def _arc_octave(*, j: int, regions: DerivationRegions, ledger_body: int) -> int:
    """Register octave for ledger-local bar j (1-based): climb from 1 to the ceiling before the
    dominant climax, hold at the top through the RETURN, then step down through the reprise into a
    0-octave cadence. Octave 0 is the presentation's register, so the ledger opens an octave above
    it -- the 'state low, restate an octave up' of the idiom -- which also makes bar 1 of the ledger
    distinct from the presentation's opening statement."""
    if j < regions.ret_start:                  # pre-climax: climb 1 -> ceiling
        span: int = max(1, regions.ret_start - 2)
        return 1 + round((j - 1) / span * (_ARC_MAX_OCTAVE - 1))
    if j <= regions.ret_end:                    # the climax sits at the top, in the dominant
        return _ARC_MAX_OCTAVE
    if j <= regions.reprise_start + 1:          # the reprise brings the theme back down
        return 1
    span = max(1, ledger_body - regions.reprise_start - 1)   # coda: descend 1 -> 0 into the cadence
    return max(0, 1 - round((j - regions.reprise_start - 1) / span))


def _is_whole_bar(*, j: int, regions: DerivationRegions) -> bool:
    """Alternate WHOLE-subject bars (the theme filling the bar in its own mixed rhythm) with CELL
    bars (a fragment + run-on passagework), so the texture SWITCHES bar to bar (operator). The
    reprise states the theme whole; the coda is figuration drive."""
    if j > regions.reprise_start + 1:           # coda: cell drive into the cadence
        return False
    if regions.reprise_start <= j <= regions.reprise_start + 1:   # reprise: the theme, whole
        return True
    return j % 2 == 1  # lawcheck: L028 parity of a bar INDEX (a position count, not a musical quantity)


def _is_breath(*, j: int, regions: DerivationRegions) -> bool:
    """Two BROAD 'breath' bars -- the theme's cell in augmented (halved-speed) values -- one before
    the dominant climax and one before the reprise. The relentless 16th motion opens out to a slower
    gait twice, never stopping (Bob: 'one place to breathe'; operator: rhythm modulation, no rests).
    Placed at phrase boundaries where a broadening reads as an arrival, not a stumble."""
    return j in (regions.ret_start - 1, regions.reprise_start - 1)


def _cell_gait(*, j: int, regions: DerivationRegions, mixed: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    """The gait for a CELL bar at ledger-local bar j: BUSY 16ths through the dominant climax and the
    coda (drive), else alternate the DOTTED lilt with the subject's MIXED rhythm so consecutive
    passage bars never share a gait."""
    if regions.ret_start <= j <= regions.ret_end or j > regions.reprise_start + 1:
        return _GAIT_BUSY
    return _GAIT_DOTTED if (j // 2) % 2 == 0 else mixed  # lawcheck: L028 parity of a bar INDEX, a position count


def _rerhythm(*, cell: GestureCell, gait: tuple[Fraction, ...]) -> GestureCell:
    """Keep the cell's PITCH contour, re-time it to *gait* (tiled). Intervals are untouched, so the
    uniqueness identity (intervals, degree) is unaffected -- this only changes the bar's gait."""
    return GestureCell(
        intervals=cell.intervals,
        durations=tuple(gait[i % len(gait)] for i in range(len(cell.durations))),  # lawcheck: L028 rotation over the gait by note INDEX, an identity (pc/degree-wrap family)
    )


def _whole_shape(*, full: GestureCell, degree: int, dealt: dict[int, int]) -> tuple[str, GestureCell]:
    """The next whole-subject shape for a bar at `degree`, dealing the palette IN ORDER and never
    repeating a shape at the same degree until all six are spent. This is what makes an octave-shifted
    restatement a genuine transformation: two whole-bars at one degree are always different lines, so
    none can photocopy another (Bob: 'transposition is not variation'). Deterministic per seed."""
    i: int = dealt.get(degree, 0)
    dealt[degree] = i + 1
    kind: str = _WHOLE_PALETTE[i % len(_WHOLE_PALETTE)]
    return kind, _transform(kind=kind, cell=full)


def _distinct(*, cell: GestureCell, degree: int, seen: set[tuple]) -> GestureCell:
    """Keep a CELL bar from sounding like an earlier one (operator: 'every bar must be different').
    The identity is (pitch shape, harmonic seat), deliberately OCTAVE-FREE: the render fits register
    to the compass, so an octave in the key would let a bar whose lift collapses onto an earlier bar's
    octave slip through as a false unique. If it collides, mutate the shape (invert, retrograde,
    retrograde-inversion) until new. Whole-bars use `_whole_shape` instead and never reach here."""
    for cand in (
        cell, invert_cell(cell=cell), retrograde_cell(cell=cell),
        retrograde_cell(cell=invert_cell(cell=cell)),
    ):
        key: tuple = (cand.intervals, degree)
        if key not in seen:
            seen.add(key)
            return cand
    seen.add((cell.intervals, degree))
    return cell                                 # exhausted (rare): accept, neighbours still differ


def _bar_material(
    *, j: int, e: LedgerEntry, full: GestureCell, head: GestureCell, tail: GestureCell,
    regions: DerivationRegions, dealt: dict[int, int], seen: set[tuple],
) -> tuple[GestureCell, bool, str]:
    """The (cell, breathe, label) for ledger-local bar j: a BROAD breath bar at a phrase boundary
    (stated then stopped); else the head-REFRAIN returning whole at the reprise (the theme stated then
    restated as a transform, re-lit an octave above the presentation -- a recognizable return, not
    figuration adrift); else a WHOLE-subject shape while one is still unspent at this degree (never a
    photocopy); else the CODA drive as a descending-run SEQUENCE into the cadence (each bar a step
    lower, never the same staircase twice); else the ledger's cell -- the gait-bearing bars re-timed
    to the bar's gait and kept distinct."""
    if _is_breath(j=j, regions=regions) and can_augment(cell=tail):
        return _distinct(cell=augment_cell(cell=tail), degree=e.degree, seen=seen), True, "breath"
    if j == regions.reprise_start:              # the head-REFRAIN returns whole, re-lit by the octave arc
        return full, False, "WHOLE state (reprise)"
    if j == regions.reprise_start + 1:          # restated as a genuine transform, never an octave photocopy
        return invert_cell(cell=full), False, "WHOLE invert (reprise)"
    if _is_whole_bar(j=j, regions=regions) and dealt.get(e.degree, 0) < len(_WHOLE_PALETTE):
        kind, cell = _whole_shape(full=full, degree=e.degree, dealt=dealt)
        return cell, False, f"WHOLE {kind}"
    if j > regions.reprise_start + 1:           # CODA: a DESCENDING-run SEQUENCE drives into the cadence
        # ONE cell (uniform reach) for every coda bar, not head/tail alternated: a descending run is
        # seated lowest-on-root, so its top note is (degree + reach); the head/tail's mismatched reaches
        # (5 vs 6) made consecutive tops coincide on the descending degree sequence (both D, both B) --
        # the same staircase twice. Uniform reach makes each bar's top track the falling degree, so the
        # coda opens a step lower each bar (a real sequence), never the identical hexachord.
        run: GestureCell = step_run(cell=head, direction=-1)
        base = _distinct(cell=run, degree=e.degree, seen=seen)
        return _rerhythm(cell=base, gait=_cell_gait(j=j, regions=regions, mixed=head.durations)), False, "coda"
    base = _distinct(cell=e.cell, degree=e.degree, seen=seen)
    return _rerhythm(cell=base, gait=_cell_gait(j=j, regions=regions, mixed=head.durations)), False, "cell"
