"""Generate the invariant spun cell via the SUBJECT GENERATOR (build step 9 B2 fix).

LAW (operator 2026-07-13, RESCOPED 2026-08-04): an imitative piece's SUBJECT/cell MUST
come from the subject generator with the appropriate filters -- never the raw mined
head-gesture pool, which is dull openings with no notion that a subject must SPIN. (The
drawer that served that pool was deleted with the melody core at T1; the law is unchanged
and is what makes this module the source.) This uses the kopfmotiv search: the head-motif producer whose parameterised
interest filters (NO-REPEAT + characteristic-leap) reject the repeated-pitch,
broken-rhythm openings the raw pool served, over a RUNNING rhythm archetype (a spinning
figure). The top-ranked filtered kopfmotiv becomes the GestureCell the Form spins.

**The 2026-08-04 rescope.** The law binds SUBJECT material only. A prelude cell is a
FIGURE -- harmony-master, tiled -- so its source became a genre PROPERTY
(`composition_model.device_schedule_cells`, `brief.cell_source`) rather than one global
answer, and the prelude took its slice's mined cell vocabulary. The measured reason this
path lost that seat: at prelude speed `_PRELUDE_SPEED` admits only uniform `[1/16]*n`
running patterns, so every seed of every prelude carried ONE rhythm identity -- the
leading invariant behind "every prelude sounds the same, despite rng".

**The invocation contract (prelude_subject_spine.md).** The generator no longer infers
what to make from the genre it was called for. A caller states a `SubjectCellRequest` --
the rhythm geometry and every admission parameter -- and the two presets below are the
contracts, not the callers' genres:

* `subject_cell_request` -- the fugal HEAD. Note counts from the kopfmotiv ZONE geometry
  (`min_zone = bl/3`, `km_dur_cap`), the tunable's mandatory characteristic leap.
  Byte-identical to the pre-contract behaviour; the invention takes it.
* `figure_cell_request` -- a motion-prelude FIGURE. Sized by TILING (the statement must
  divide the composing bar) and requiring no leap. Zone-free: a prelude has no
  fortspinnung or kadenz zone for a head to sit in front of.

The prelude therefore draws from the generator again -- as a figure, on its own terms --
rather than being excluded from it because the only contract on offer was a fugal one.
Whether a cell is generated or mined stays `cell_source`; WHICH contract the generator is
called under is `cell_kind`, because both device_schedule genres now generate.
"""
import dataclasses
import random
from fractions import Fraction
from typing import Callable

from common.domain import GestureCell, ResolvedBrief
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv import search_kopfmotiv
from subject_generator.layer1_harmony import build_harmonic_skeleton
from theory.metre import bar_length
from theory.rhythm_km_templates import enumerate_km_rhythm_patterns
from theory.sg_constants import (
    KM_MAX_NOTES_OFFSET,
    KM_MIN_NOTES,
    KM_MIN_CHARACTERISTIC_LEAPS,
    KOPFMOTIV_SPAN_FUGUE,
    KOPFMOTIV_SPAN_INV,
)

_RUNNING = "running"
# A prelude spins FAST: the kopfmotiv must move in sixteenths (operator 2026-07-13,
# the 'speed' parameter). A short 16th cell tiled per bar becomes a running figure.
_PRELUDE_SPEED = Fraction(1, 16)

# The figure contract requires NO characteristic leap. Not a tuning: BWV 863's mined
# motion-prelude figure ([1, 1, -2, 1, 2, 2, -1, -1], motion_preludes_cells.yaml) spans
# no interval wider than a third, so the tunable's mandatory leap refuses a real Bach
# figure of this very slice. The corpus states the requirement is absent, not small.
_FIGURE_REQUIRED_LEAPS: int = 0


@dataclasses.dataclass(frozen=True)
class SubjectCellRequest:
    """WHAT the caller wants the kopfmotiv search to make -- the invocation contract.

    Every admission parameter the cell draw depends on is named here, so the caller
    states them rather than the generator inheriting them from a genre string. The
    two builders below are the presets (`subject_cell_request` /
    `figure_cell_request`); a caller wanting something else constructs one directly.

    ``note_duration``  the running note value every candidate rhythm is built from.
    ``note_counts``    the admissible note counts; each yields one uniform rhythm.
    ``min_characteristic_leaps``  realised leaps a candidate must contain (0 = none).
    ``span_limit``     the melodic-quality span normaliser (NOT a filter -- nothing
                       rejects a candidate on span; it only scales one of the seven
                       melodic components).
    """
    note_duration: Fraction
    note_counts: tuple[int, ...]
    min_characteristic_leaps: int
    span_limit: int

    def __post_init__(self) -> None:
        assert self.note_duration > 0, (
            f"note_duration must be positive, got {self.note_duration}")
        assert self.note_counts, (
            "a SubjectCellRequest must admit at least one note count; an empty set "
            "means the caller's geometry rules every cell out -- fix the geometry, "
            "never widen it here")
        assert min(self.note_counts) >= 2, (
            f"a cell needs at least 2 notes to carry an interval, got "
            f"{sorted(self.note_counts)}")
        assert self.min_characteristic_leaps >= 0, (
            f"min_characteristic_leaps must be non-negative, got "
            f"{self.min_characteristic_leaps}")


def _km_note_ceiling(brief: ResolvedBrief) -> int:
    """The head-note ceiling both contracts share: `km_max` as the kopfmotiv zone
    has always derived it (subject_length_bars + the tunable offset)."""
    return brief.subject_length_bars + KM_MAX_NOTES_OFFSET


def _span_limit(brief: ResolvedBrief) -> int:
    """The melodic-quality span normaliser `search_kopfmotiv` derives from stretto.
    Restated here so a request carries it explicitly; the value is unchanged."""
    return KOPFMOTIV_SPAN_FUGUE if brief.stretto == "required" else KOPFMOTIV_SPAN_INV


def subject_cell_request(brief: ResolvedBrief) -> SubjectCellRequest:
    """The SUBJECT contract -- the fugal head, unchanged.

    Its note counts come from the kopfmotiv ZONE geometry (`min_zone = bl/3`,
    `km_dur_cap = (total - min_zone)/2`), which is what sizes a head sitting inside a
    subject's three zones, and its leap requirement is the tunable. Byte-identical to
    the pre-contract behaviour: the same call, the same patterns, the same gates."""
    bl: Fraction = bar_length(metre=brief.metre)
    length_bars: int = brief.subject_length_bars
    patterns: list = enumerate_km_rhythm_patterns(
        total_dur=bl * length_bars, length_bars=length_bars, bl=bl,
        rhythmic_archetype=_RUNNING, speed=_PRELUDE_SPEED)
    assert patterns, "no kopfmotiv rhythm patterns for the brief (check metre/length)"
    for pat in patterns:
        assert set(pat) == {_PRELUDE_SPEED}, (
            f"the subject contract expects the uniform running patterns "
            f"`_running_patterns_at_speed` emits at speed {_PRELUDE_SPEED}; got {pat}")
    return SubjectCellRequest(
        note_duration=_PRELUDE_SPEED,
        note_counts=tuple(len(p) for p in patterns),
        min_characteristic_leaps=KM_MIN_CHARACTERISTIC_LEAPS,
        span_limit=_span_limit(brief),
    )


def figure_cell_request(brief: ResolvedBrief) -> SubjectCellRequest:
    """The FIGURE contract -- a motion-prelude cell, sized by TILING, not by zones.

    A figure is stated whole and repeated across the bar (`realizer.spun_cell.
    spin_bar_figure` tiles it and truncates the last statement at the bar line), so its
    statement MUST divide the composing bar -- exactly the invariant `_fits_metre`
    already enforces on the mined pool, and the one the generator path has never had.
    That is the whole geometry: no `min_zone`, no `km_dur_cap`, because a prelude has no
    fortspinnung or kadenz zone for a head to sit in front of.

    Measured consequence at 4/4 with 1/16 notes: only a 4-note statement divides the
    bar (4/16), so the 3-note cells the zone rule also admitted -- which tiled to
    statements at 0, 3/16, 6/16, 9/16, 12/16 plus a one-note stub before the barline,
    an accent pattern contradicting the metre in every bar -- are gone.

    The note value is the genre's declared figuration GRAIN (`base_subdivision`, D016 --
    a brief knob, not a corpus read), so the contract states the grain the genre already
    declares rather than a second copy of it."""
    bl: Fraction = bar_length(metre=brief.metre)
    note_duration: Fraction = Fraction(1, brief.base_subdivision)
    ceiling: int = _km_note_ceiling(brief)
    counts: tuple[int, ...] = tuple(
        n for n in range(KM_MIN_NOTES, ceiling + 1)
        if (bl / (note_duration * n)).denominator == 1
    )
    assert counts, (
        f"no figure statement of {KM_MIN_NOTES}-{ceiling} notes at "
        f"{note_duration} divides a {brief.metre[0]}/{brief.metre[1]} bar "
        f"(bar length {bl}), so no drawn cell could tile it whole. Raise the genre's "
        f"`subject_length_bars` (which lifts the note ceiling) or compose this genre "
        f"at a grain its bar divides -- never admit a statement that cannot tile.")
    return SubjectCellRequest(
        note_duration=note_duration,
        note_counts=counts,
        min_characteristic_leaps=_FIGURE_REQUIRED_LEAPS,
        span_limit=_span_limit(brief),
    )


def _cell_of(candidate: KopfmotivCandidate) -> GestureCell:
    """One ranked kopfmotiv candidate as a spun cell: its signed diatonic interval SHAPE
    (consecutive pitch-level diffs) plus its coupled RHYTHM."""
    intervals: tuple[int, ...] = tuple(
        candidate.pitch_levels[i + 1] - candidate.pitch_levels[i]
        for i in range(len(candidate.pitch_levels) - 1))
    return GestureCell(intervals=intervals, durations=candidate.durations)


def generate_subject_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    request: SubjectCellRequest,
    seats: "Callable[[GestureCell], bool] | None" = None,
) -> GestureCell:
    """The top filtered kopfmotiv as a spun cell (signed diatonic intervals + rhythm).

    *request* is the invocation contract: the caller states the rhythm geometry and the
    admission parameters, and nothing here is inferred from the genre. The two presets are
    `subject_cell_request` (the fugal head, unchanged) and `figure_cell_request` (a
    motion-prelude figure, sized by tiling and requiring no leap).

    When *seats* is given, return the TOP-RANKED candidate whose cell it accepts, not blindly
    the first (#0163): the device_schedule Form passes a seatability gate so a cell whose reach
    cannot be born in the figure voice's compass is skipped in favour of the next-best that can
    -- fixing feasibility at the draw (L021). Without *seats* the first candidate is returned
    unchanged (byte-identical for every other caller). Never a silent fallback: if no candidate
    seats, the assert names the fix rather than shipping an over-reaching cell."""
    harmonic_slots: list[str] = build_harmonic_skeleton(
        brief=brief, length_bars=brief.subject_length_bars, rng=rng)
    patterns: list[list[Fraction]] = [
        [request.note_duration] * n for n in request.note_counts]
    candidates: list[KopfmotivCandidate] = search_kopfmotiv(
        brief=brief, harmonic_slots=harmonic_slots, rhythm_patterns=patterns, rng=rng,
        min_characteristic_leaps=request.min_characteristic_leaps,
        span_limit_override=request.span_limit)
    assert candidates, (
        "the subject generator produced no kopfmotiv candidate -- loosen the brief's "
        "archetype/interval filters, never fall back to a raw mined opening")
    if seats is None:
        return _cell_of(candidates[0])
    for candidate in candidates:
        cell: GestureCell = _cell_of(candidate)
        if seats(cell):
            return cell
    assert False, (
        f"no seatable spun cell among {len(candidates)} kopfmotiv candidates (brief seed "
        f"{brief.seed}): every candidate's figure over-reaches the spun seat on this scoring's "
        f"figure compass. Widen the figure voice's compass in the scoring or the subject "
        f"generator's kopfmotiv reach so a seatable cell exists (#0163).")
