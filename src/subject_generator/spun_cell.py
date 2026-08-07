"""Generate the invariant spun cell via the SUBJECT GENERATOR (build step 9 B2 fix).

LAW (operator 2026-07-13, RESCOPED 2026-08-04): an imitative piece's SUBJECT/cell MUST
come from the subject generator with the appropriate filters -- never the raw mined
head-gesture pool, which is dull openings with no notion that a subject must SPIN. (The
drawer that served that pool was deleted with the melody core at T1; the law is unchanged
and is what makes this module the source.) This uses the kopfmotiv search: the head-motif producer whose parameterised
interest filters (NO-REPEAT + characteristic-leap) reject the repeated-pitch,
broken-rhythm openings the raw pool served, over a RUNNING rhythm archetype (a spinning
figure). The top-ranked filtered kopfmotiv becomes the GestureCell the Form spins.

**The 2026-08-04 rescope, and why this module is no longer the prelude's source.** The
law now binds SUBJECT material only. A prelude cell is a FIGURE -- harmony-master, tiled
-- and its canonical source is its slice's own mined cell vocabulary
(`composition_model.device_schedule_cells`, drawn per genre via `brief.cell_source`).
The measured reason this path lost that seat: at prelude speed `_PRELUDE_SPEED` admits
only uniform `[1/16]*n` running patterns, so every seed of every prelude carried ONE
rhythm identity -- the leading invariant behind the operator's "every prelude sounds the
same, despite rng". The re-mined prelude slice states ten distinct rhythms at 4/4. This
is a scope correction, not a demotion: for a subject, generated-and-filtered still beats
mined, and the imitative genres are unchanged.
"""
import random
from fractions import Fraction
from typing import Callable

from common.domain import GestureCell, ResolvedBrief
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv import search_kopfmotiv
from subject_generator.layer1_harmony import build_harmonic_skeleton
from theory.metre import bar_length
from theory.rhythm_km_templates import enumerate_km_rhythm_patterns

_RUNNING = "running"
# A prelude spins FAST: the kopfmotiv must move in sixteenths (operator 2026-07-13,
# the 'speed' parameter). A short 16th cell tiled per bar becomes a running figure.
_PRELUDE_SPEED = Fraction(1, 16)


def _cell_of(candidate: KopfmotivCandidate) -> GestureCell:
    """One ranked kopfmotiv candidate as a spun cell: its signed diatonic interval SHAPE
    (consecutive pitch-level diffs) plus its coupled RHYTHM."""
    intervals: tuple[int, ...] = tuple(
        candidate.pitch_levels[i + 1] - candidate.pitch_levels[i]
        for i in range(len(candidate.pitch_levels) - 1))
    return GestureCell(intervals=intervals, durations=candidate.durations)


def generate_subject_cell(
    *, brief: ResolvedBrief, rng: random.Random,
    seats: "Callable[[GestureCell], bool] | None" = None,
) -> GestureCell:
    """The top filtered kopfmotiv as a spun cell (signed diatonic intervals + rhythm).

    When *seats* is given, return the TOP-RANKED candidate whose cell it accepts, not blindly
    the first (#0163): the device_schedule Form passes a seatability gate so a cell whose reach
    cannot be born in the figure voice's compass is skipped in favour of the next-best that can
    -- fixing feasibility at the draw (L021). Without *seats* the first candidate is returned
    unchanged (byte-identical for every other caller). Never a silent fallback: if no candidate
    seats, the assert names the fix rather than shipping an over-reaching cell."""
    bl: Fraction = bar_length(metre=brief.metre)
    length_bars: int = brief.subject_length_bars
    harmonic_slots: list[str] = build_harmonic_skeleton(
        brief=brief, length_bars=length_bars, rng=rng)
    patterns: list = enumerate_km_rhythm_patterns(
        total_dur=bl * length_bars, length_bars=length_bars, bl=bl,
        rhythmic_archetype=_RUNNING, speed=_PRELUDE_SPEED)
    assert patterns, "no kopfmotiv rhythm patterns for the prelude brief (check metre/length)"
    candidates: list[KopfmotivCandidate] = search_kopfmotiv(
        brief=brief, harmonic_slots=harmonic_slots, rhythm_patterns=patterns, rng=rng)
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
