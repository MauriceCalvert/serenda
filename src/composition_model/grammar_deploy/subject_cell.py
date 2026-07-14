"""Generate the invariant spun cell via the SUBJECT GENERATOR (build step 9 B2 fix).

LAW (operator 2026-07-13): a piece's subject/cell MUST come from the subject
generator with the appropriate filters -- never the raw mined head-gesture pool
(choose_head), which is dull openings with no notion that a subject must SPIN. This
uses the kopfmotiv search: the head-motif producer whose parameterised interest
filters (NO-REPEAT + characteristic-leap) reject the repeated-pitch, broken-rhythm
openings the raw pool served, over a RUNNING rhythm archetype (a spinning figure).
The top-ranked filtered kopfmotiv becomes the GestureCell the arch spins.
"""
import random
from fractions import Fraction

from common.domain import GestureCell, ResolvedBrief
from subject_generator.kopfmotiv import search_kopfmotiv
from subject_generator.layer1_harmony import build_harmonic_skeleton
from theory.metre import bar_length
from theory.rhythm_km_templates import enumerate_km_rhythm_patterns

_RUNNING = "running"
# A prelude spins FAST: the kopfmotiv must move in sixteenths (operator 2026-07-13,
# the 'speed' parameter). A short 16th cell tiled per bar becomes a running figure.
_PRELUDE_SPEED = Fraction(1, 16)


def generate_subject_cell(*, brief: ResolvedBrief, rng: random.Random) -> GestureCell:
    """The top filtered kopfmotiv as a spun cell (signed diatonic intervals + rhythm)."""
    bl: Fraction = bar_length(metre=brief.metre)
    length_bars: int = brief.subject_length_bars
    harmonic_slots: list[str] = build_harmonic_skeleton(
        brief=brief, length_bars=length_bars, rng=rng)
    patterns: list = enumerate_km_rhythm_patterns(
        total_dur=bl * length_bars, length_bars=length_bars, bl=bl,
        rhythmic_archetype=_RUNNING, speed=_PRELUDE_SPEED)
    assert patterns, "no kopfmotiv rhythm patterns for the prelude brief (check metre/length)"
    candidates: list = search_kopfmotiv(
        brief=brief, harmonic_slots=harmonic_slots, rhythm_patterns=patterns, rng=rng)
    assert candidates, (
        "the subject generator produced no kopfmotiv candidate -- loosen the brief's "
        "archetype/interval filters, never fall back to a raw mined opening")
    best = candidates[0]
    intervals: tuple[int, ...] = tuple(
        best.pitch_levels[i + 1] - best.pitch_levels[i]
        for i in range(len(best.pitch_levels) - 1))
    return GestureCell(intervals=intervals, durations=best.durations)
