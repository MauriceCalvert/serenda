# Degree convention: 1-based. Duration convention: whole-note units.

"""The accompanied canon's bass GRID (design section 5.1, R-5): WHEN the free bass attacks and WHAT
each motivic statement anchors to. The realisation (the counterpoint solve against the fixed pair)
is `canon.canon_bass`; this module is pure planning.

The grid ALTERNATES motivic subject statements (its rhythm + contour, root-anchored) with free
running passagework (operator 2026-09-02: liked both, "can I have both?").

What a statement anchors to is now the piece's OWN harmony: the inferred `HarmonicGrid` slot
sounding where that statement begins (canon_breathing_solution.md Stage B). It used to be a private
per-bar surrogate -- one goal degree per journey phase, held for the whole phase -- which neither the
pair, the checker nor the close read, so the bass harmonised a plan nothing else in the piece agreed
with and its root changed three or four times in sixteen bars. That surrogate (`progression`, its
`triad` companion and the prelude-journey vocabulary import) is deleted with the plan it served.
"""

import random
from fractions import Fraction
from itertools import accumulate

from common.domain import HarmonicGrid
from theory.grid_harmony import natural_scale_pcs, slot_at
from weave.weave_line import WeaveLine, sliced

_DEGREES_PER_OCTAVE: int = 7
_OCTAVE: int = 12
# Octaves to consider when seating a degree: twelve covers every MIDI pitch, so the search over
# them is exhaustive rather than merely wide.
_MAX_OCTAVES: int = 12
_BASS_RHYTHM_SALT: int = 0x0BA5
# Running-passage rhythm cells (fractions of a bar), Goldberg-gait (eighth-dominant, quarters, the
# odd longer value; canonical.db mvt 597). Used on the FREE connective spans of the alternating bass.
_BAR_PATTERNS: tuple[tuple[Fraction, ...], ...] = (
    (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 8), Fraction(1, 8), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8)),
    (Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)),
)
_PATTERN_WEIGHTS: tuple[int, ...] = (0, 2, 5, 3, 0)   # moving eighth-note groups in connective spans


def slot_root_degree(*, grid: HarmonicGrid, key: str, onset: Fraction) -> int:
    """The 1-based degree of `key` the grid's slot at `onset` is rooted on.

    The inferred grid is diatonic to the home key by construction (`canon_grid_infer` reads only the
    home key's own triads), so a root outside the scale means the grid was built by something else --
    a refusal, not a rounding."""
    root_pc: int = slot_at(grid=grid, onset=onset).root_pc % _OCTAVE
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    assert root_pc in scale, (
        f"the harmonic slot at {onset} is rooted on pitch class {root_pc}, not a natural degree of "
        f"{key!r} (scale {list(scale)}); the free bass anchors its statements to a DEGREE, so a "
        f"borrowed root must be declared through the slot rather than resolved here")
    return scale.index(root_pc) + 1


def _root_pos(*, pm, degree: int, near_midi: int, band: tuple[int, int]) -> int:
    """The diatonic position of a 1-based `degree` in the octave whose pitch is nearest `near_midi`,
    restricted to the octaves the bass's own compass can actually play.

    `near_midi` is the bass's register anchor (`canon_bass._bass_anchor`, an octave below the lower
    strict voice's median). A per-unit anchor read off the pair at each statement's start was tried
    and measured inert -- the seat is octave-granular and the texture moves less than an octave over
    a body (canon_breathing_solution.md Stop 3) -- so the one anchor stays. Restricting to playable
    octaves is the difference between a target and a wish: a root seated outside the compass is one the
    solver can never reach."""
    lo, hi = band
    playable: list[int] = [
        octave * _DEGREES_PER_OCTAVE + (degree - 1) for octave in range(_MAX_OCTAVES)
        if lo <= pm(octave * _DEGREES_PER_OCTAVE + (degree - 1)) <= hi]
    assert playable, (
        f"degree {degree} sounds nowhere inside the free bass's compass {band}; the consort has "
        f"seated a voice that cannot play a scale degree -- fix the scoring, not the plan")
    return min(playable, key=lambda pos: abs(pm(pos) - near_midi))


def _append_run(
    *, rng: random.Random, t: Fraction, seg_end: Fraction, bar_length: Fraction,
    onsets: list[Fraction], durs: list[Fraction], figs: list[int | None], upper_attacks: frozenset[Fraction] = frozenset(),
    rhythm_rank: int = 0,
) -> Fraction:
    """Append a free RUNNING span [t, seg_end) of drawn walking cells (no figure target); return
    the new time cursor."""
    while t < seg_end:
        patterns = [rng.choices(_BAR_PATTERNS, weights=_PATTERN_WEIGHTS, k=1)[0]]
        if upper_attacks:
            patterns.extend(pattern for pattern, weight in zip(_BAR_PATTERNS, _PATTERN_WEIGHTS) if weight)
        if rhythm_rank:
            patterns.extend(pattern for pattern, weight in zip(_BAR_PATTERNS, _PATTERN_WEIGHTS) if weight)
        ordered = sorted(dict.fromkeys(patterns), key=lambda cell: sum(
            t + offset * bar_length in upper_attacks for offset in accumulate(cell[:-1])
        ))
        pattern = ordered[rhythm_rank % len(ordered)]
        for frac in pattern:
            if t >= seg_end:
                break
            d: Fraction = min(frac * bar_length, seg_end - t)
            onsets.append(t)
            durs.append(d)
            figs.append(None)
            t += d
    return t


def sustained_chord_costs(
    *, grid: HarmonicGrid, key: str, onsets: list[Fraction], durations: list[Fraction],
) -> tuple[frozenset[int], ...]:
    """Price bass notes that sustain into a slot where their sounding pitch is foreign."""
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    costs: list[frozenset[int]] = []
    for onset, duration in zip(onsets, durations, strict=True):
        start = slot_at(grid=grid, onset=onset)
        later = [slot for slot in grid.slots if onset < slot.start < onset + duration]
        costs.append(frozenset(
            degree for degree, pc in enumerate(scale, start=1)
            if any((pc + int(pc in start.raised_natural_pcs)) % _OCTAVE
                   not in slot.chord_pcs for slot in later)
        ))
    return tuple(costs)


def mixed_grid(
    *, subject: WeaveLine, grid: HarmonicGrid, key: str, span_start: Fraction,
    body_end: Fraction, bar_length: Fraction, bass_base0: int, pm, seed: int,
    band: tuple[int, int], upper_attacks: frozenset[Fraction] = frozenset(), rhythm_rank: int = 0,
) -> tuple[list[Fraction], list[Fraction], list[int | None]]:
    """The ALTERNATING bass grid: odd units STATE the subject (its rhythm, its contour anchored to
    the inferred grid's own root at the unit's start -> a `figure_target` per note), even units RUN
    freely (walking passagework -> no figure target). Returns (onsets_abs, durations, figs).

    Each statement's root is seated in the octave nearest the bass's anchor `bass_base0`, inside the
    bass's own compass `band`."""
    rng = random.Random(seed + _BASS_RHYTHM_SALT)
    subj_dur: Fraction = sum(subject.durations, Fraction(0))
    onsets: list[Fraction] = []
    durs: list[Fraction] = []
    figs: list[int | None] = []
    head = sliced(subject, 0, min(len(subject.degrees), 3)) if upper_attacks else subject
    t: Fraction = span_start
    unit: int = 0
    while t < body_end:
        root_off: int = _root_pos(
            pm=pm, degree=slot_root_degree(grid=grid, key=key, onset=t),
            near_midi=pm(bass_base0), band=band) - bass_base0
        if unit % 2 == 0:  # lawcheck: L028 alternate motivic statement / running passagework by unit parity -- an authored bass texture (operator "can I have both?"), ear-gated
            for pl, dur in zip(head.pitch_levels, head.durations):
                if t >= body_end:
                    break
                onsets.append(t)
                durs.append(min(dur, body_end - t))
                figs.append(root_off + pl)
                t += dur
            if upper_attacks:
                t = _append_run(rng=rng, t=t, seg_end=min(span_start + (unit + 1) * subj_dur, body_end),
                                bar_length=bar_length, onsets=onsets, durs=durs, figs=figs,
                                upper_attacks=upper_attacks, rhythm_rank=rhythm_rank)
        else:                                                # RUN freely (walking passagework)
            t = _append_run(rng=rng, t=t, seg_end=min(t + subj_dur, body_end),
                            bar_length=bar_length, onsets=onsets, durs=durs, figs=figs,
                            upper_attacks=upper_attacks, rhythm_rank=rhythm_rank)
        unit += 1
    return onsets, durs, figs
