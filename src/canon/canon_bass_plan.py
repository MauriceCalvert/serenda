# Degree convention: 1-based. Duration convention: whole-note units.

"""The accompanied canon's bass PLAN (design section 5.1, R-5): WHAT the free bass plays -- the
planned functional progression and the alternating motivic/running grid. The realisation (the
counterpoint solve against the fixed pair) is `canon.canon_bass`; this module is pure planning.

The progression is the planned itinerary (`plan_journey`) read as FUNCTIONAL stations in the home
key -- the octave pair is diatonic home and cannot modulate, so the achievable journey is
functional-in-key (a dwelt-on V, a pre-dominant ii), not a key journey. The grid ALTERNATES motivic
subject statements (its rhythm + contour, root-anchored) with free running passagework (operator
2026-09-02: liked both, "can I have both?").
"""

import random
from fractions import Fraction
from pathlib import Path

from planner.journey_planner import plan_journey
from planner.journey_vocabulary import load_journey_vocabulary
from weave.weave_line import WeaveLine

# The planned-itinerary vocabulary (as canon_arch / device_schedule_spine locate it; canon must
# not import analysis, A009 -- path from this file's location).
_VOCAB_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "mined" / "preludes" / "prelude_journey.yaml"
)
_JOURNEY_MODE: str = "backbone"          # a clear single arch for the first audition (ear-tunable)
_DEGREES_PER_OCTAVE: int = 7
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
_PATTERN_WEIGHTS: tuple[int, ...] = (1, 3, 3, 2, 1)   # eighth-mixed walks favoured; Goldberg gait


def triad(degree: int) -> frozenset[int]:
    """The diatonic triad on a 1-based scale degree, as 1-based degrees."""
    return frozenset(((degree - 1 + k) % _DEGREES_PER_OCTAVE) + 1 for k in (0, 2, 4))


def progression(*, seed: int, home_key: str, total_bars: int) -> list[int]:
    """Per-bar chord-root degree from the PLANNED itinerary, as functional stations in the home
    key. The journey's phase boundaries -- scaled to the body -- change the harmonic goal; within
    a phase the goal degree holds."""
    journey = plan_journey(
        vocabulary=load_journey_vocabulary(_VOCAB_PATH),
        seed=seed, home_key=home_key, mode=_JOURNEY_MODE)
    jt: int = journey.total_bars
    out: list[int] = []
    for bar in range(total_bars):
        frac: float = bar / total_bars  # lawcheck: L028 normalise a bar index to [0,1) to map body bars onto the journey's phases (bars to bars, one length to another)
        degree: int = journey.phases[-1].goal.degree
        for ph in journey.phases:
            if (ph.start_bar - 1) / jt <= frac < (ph.start_bar - 1 + ph.bars) / jt:
                degree = ph.goal.degree
                break
        out.append(degree)
    return out


def _root_pos(*, pm, degree: int, near: int) -> int:
    """The diatonic position of a 1-based `degree` in the octave whose pitch is nearest `near`."""
    return min((octave * _DEGREES_PER_OCTAVE + (degree - 1) for octave in range(0, 12)),
               key=lambda pos: abs(pm(pos) - pm(near)))


def _append_run(
    *, rng: random.Random, t: Fraction, seg_end: Fraction, bar_length: Fraction,
    onsets: list[Fraction], durs: list[Fraction], figs: list[int | None],
) -> Fraction:
    """Append a free RUNNING span [t, seg_end) of drawn walking cells (no figure target); return
    the new time cursor."""
    while t < seg_end:
        for frac in rng.choices(_BAR_PATTERNS, weights=_PATTERN_WEIGHTS, k=1)[0]:
            if t >= seg_end:
                break
            d: Fraction = min(frac * bar_length, seg_end - t)
            onsets.append(t)
            durs.append(d)
            figs.append(None)
            t += d
    return t


def mixed_grid(
    *, subject: WeaveLine, prog: list[int], span_start: Fraction, body_end: Fraction,
    bar_length: Fraction, bass_base0: int, pm, seed: int,
) -> tuple[list[Fraction], list[Fraction], list[int | None]]:
    """The ALTERNATING bass grid: odd units STATE the subject (its rhythm, contour root-anchored ->
    a `figure_target` per note), even units RUN freely (walking passagework -> no figure target).
    Returns (onsets_abs, durations, figs) -- both the motivic and the running bass in one line."""
    rng = random.Random(seed + _BASS_RHYTHM_SALT)
    subj_dur: Fraction = sum(subject.durations, Fraction(0))
    onsets: list[Fraction] = []
    durs: list[Fraction] = []
    figs: list[int | None] = []
    t: Fraction = span_start
    unit: int = 0
    while t < body_end:
        root_deg: int = prog[min(int(t / bar_length), len(prog) - 1)]
        root_off: int = _root_pos(pm=pm, degree=root_deg, near=bass_base0) - bass_base0
        if unit % 2 == 0:  # lawcheck: L028 alternate motivic statement / running passagework by unit parity -- an authored bass texture (operator "can I have both?"), ear-gated
            for pl, dur in zip(subject.pitch_levels, subject.durations):
                if t >= body_end:
                    break
                onsets.append(t)
                durs.append(min(dur, body_end - t))
                figs.append(root_off + pl)
                t += dur
        else:                                                # RUN freely (walking passagework)
            t = _append_run(rng=rng, t=t, seg_end=min(t + subj_dur, body_end),
                            bar_length=bar_length, onsets=onsets, durs=durs, figs=figs)
        unit += 1
    return onsets, durs, figs
