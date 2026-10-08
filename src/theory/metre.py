"""Metre, beat, duration, and onset helpers.

Every length and onset this module returns is a `common.ticks.Ticks` (the bar, the beat, the
grid points), bit-identical to the Fraction it replaces; an onset handed in may still be a
Fraction from a not-yet-migrated producer and is read through `time_ticks`. The strong-beat and
pulse predicates run on raw tick ints: they were a million Fraction `__eq__` / `_add` calls per
walk in the walk session's profile (2026-10-08, `docs/Tier3_Design/ticks_duration.md` S6).
"""

from fractions import Fraction

from common.ticks import Ticks, time_ticks
from common.ticks_identity import ticks_of
from theory.sg_constants import (
    VALID_DURATIONS,
)

__all__ = [
    "beat_length",
    "bar_and_beat",
    "bar_length",
    "build_onset_list",
    "degree_sounding_at",
    "is_compound_metre",
    "is_strong_beat_onset",
    "nearest_valid_duration",
    "slots_per_bar",
    "split_to_valid",
    "strong_beat_onsets_in_range",
]


def slots_per_bar(harmonic_rhythm: str, metre: tuple[int, int]) -> int:
    """Return the number of harmonic-rhythm slots per bar."""
    if harmonic_rhythm == "bar":
        return 1
    if harmonic_rhythm == "half_bar":
        return 2
    if harmonic_rhythm == "beat":
        return metre[0]
    assert False, f"Unknown harmonic_rhythm: {harmonic_rhythm!r}; expected bar|half_bar|beat"


def bar_length(metre: tuple[int, int]) -> Ticks:
    """Return bar duration in whole-note units."""
    return Ticks(metre[0], metre[1])


def beat_length(metre: tuple[int, int]) -> Ticks:
    """The NOTATED BEAT in whole-note units: a dotted unit in a compound metre, the denominator unit
    otherwise. It is the unit a felt beat occupies, which is why a figure that spins one cell per beat
    reads the same length in 4/4 and in 3/4 (docs/Tier3_Design/cello_prelude.md section 11)."""
    return Ticks(3 if is_compound_metre(metre=metre) else 1, metre[1])


def beat_ceiling(*, offset: Fraction, metre: tuple[int, int]) -> Fraction:
    """The first BEAT (`beat_length`) at or after *offset*, a whole-note distance from a barline:
    where an entry that waits for the beat opens (operator ruling 2026-09-28, round up to the
    beat). An offset already on a beat is returned unchanged."""
    beat: Fraction = beat_length(metre=metre)
    return -((-offset) // beat) * beat


def bar_and_beat(onset: Fraction, metre: tuple[int, int]) -> tuple[int, Fraction]:
    """The 1-BASED (bar, beat) of an absolute whole-note onset: onset 0 is bar 1
    beat 1 (CLAUDE.md numbers bars from 1, and so does every report an operator
    reads).

    The beat counts the metre's own denominator units and stays a Fraction, so an
    onset off the beat grid reports beat 4 3/4 and can be rendered as such -- a
    float rounds it to 5, naming a beat the bar does not have.

    The corpus has its own `bar_and_beat` (corpus.tools.canonical.quantise_rebar):
    it reads a MetreMap, because a corpus movement changes metre mid-piece, which a
    single `metre` tuple cannot express. The two compute the same idea over
    different inputs and cannot share an implementation.
    """
    assert onset >= 0, f"bar_and_beat: negative onset {onset}"
    bl: Ticks = bar_length(metre=metre)
    beat_unit: Ticks = Ticks(1, metre[1])
    return int(onset // bl) + 1, (onset % bl) / beat_unit + 1


def is_compound_metre(metre: tuple[int, int]) -> bool:
    """True for a compound metre, whose beat is a dotted note spanning THREE
    sub-units (6/8, 9/8, 12/8, 6/16 ...). Simple triple 3/8 is NOT compound:
    its numerator is 3, so its bar is THREE eighth beats, not one dotted-quarter
    beat (#0476, operator ruling 2026-09-21 -- `output.rhythm_split` read it the
    other way until then and was the only reader that did). This grouping decides
    where the metrical accents fall for the strong-beat helpers below."""
    num, den = metre
    return den in (8, 16) and num % 3 == 0 and num > 3  # lawcheck: L028 a numerator is a COUNT of denominator units -- its divisibility and its size, one unit, no clock


def has_half_bar(metre: tuple[int, int]) -> bool:
    """True when the bar divides into two equal groups of its felt beats -- 2/4, 4/4, 2/2 (an even
    count of simple beats), 6/8, 12/8 (an even count of dotted beats) -- so its midpoint is a beat
    and a harmony can change there. A triple bar (3/4, 3/8, 9/8) has no half: its midpoint falls
    inside a beat (prelude_break_plan.md S5.3 B3, measured: Bach's triple-metre preludes keep one
    chord in about half their bars and change on beat 2 or 3, never at a midpoint)."""
    return (metre[0] // 3 if is_compound_metre(metre=metre) else metre[0]) % 2 == 0  # lawcheck: L028 the parity of a count of felt beats -- one unit, no clock


def is_pulse_onset(onset: Fraction, metre: tuple[int, int]) -> bool:
    """True if onset falls on the bar's PULSE -- the tread an accompaniment walks on.

    A TRIPLE bar treads every beat (a minuet is stepped one-two-three); a duple or quadruple bar
    treads every second beat (a 4/4 gavotte treads the half-bar); a compound bar treads its dotted
    beats. Every pulse is a beat, and in 4/4 the pulse and the accent coincide.

    Distinct from `is_strong_beat_onset`, and the distinction is the point. That one is the
    metrical ACCENT, which a dissonance is judged against: a 3/4 bar accents its downbeat ALONE.
    This one is where a dance puts its feet and a continuo puts its roots, which in 3/4 is all
    three beats.

    They were one function, and the accent was standing in for the pulse. It went unnoticed
    because the accent was computed with a `% 2` alternation that, in a triple bar, wrongly
    marked beat 3 -- landing near enough to a tread to pass. Correcting the accent starved the
    gait's melody of anchors until its bass could not harmonise it, which is how the conflation
    surfaced. The gait, the continuo and the arioso accompaniment all read this; every one of
    them already called the result `pulses`."""
    beat_pos, off_beat = _beat_position(onset=onset, metre=metre)
    if off_beat:
        return False
    if is_compound_metre(metre=metre):
        return beat_pos % 3 == 0  # lawcheck: L028 a compound bar IS groups of three beats; the modulus is that grouping, not a clock
    if metre[0] % 2:  # lawcheck: L028 an odd beat count is the definition of a triple/irregular bar, not a period
        return True
    return beat_pos % 2 == 0  # lawcheck: L028 a duple bar IS groups of two beats; the same grouping identity is_strong_beat_onset reads


def _beat_position(*, onset: Ticks | Fraction, metre: tuple[int, int]) -> tuple[int, int]:
    """(the 0-based denominator-unit beat *onset* falls on within its bar, the ticks past that beat):
    the one bar-relative reading the pulse and accent predicates share, on raw ints."""
    bar: int = ticks_of(metre[0], metre[1])
    return divmod(time_ticks(onset) % bar, ticks_of(1, metre[1]))  # lawcheck: L028 a time's place in its bar: onset // bar, the same-unit coordinate conversion L028 names legal


def is_strong_beat_onset(onset: Fraction, metre: tuple[int, int]) -> bool:
    """True if onset falls on a metrical strong beat.

    A bar's accents fall at the head of each GROUP: two sub-units in a simple
    metre (4/4 -> beats 1, 3), three in a compound one (9/8 -> beats 1, 4, 7 =
    sub-unit positions 0, 3, 6). A bar that does not divide into whole groups
    has exactly ONE accent, its downbeat: a 3/4 bar is three crotchets, which is
    not two groups of anything, so beat 1 is strong and beats 2 AND 3 are weak.

    Two corrections, the same mistake twice. The original unconditional ``% 2``
    was written for 4/4 and marked the weak beats of a COMPOUND bar strong -- a
    passing tone on the 3rd eighth of 9/8 read as an unprepared strong-beat
    dissonance (R015), rejecting real Bach. That was repaired for compound metre
    and left running for odd SIMPLE metre, where the alternation restarts each
    bar and so lands on the last beat: 3/4 reported beats 1 and 3, making the
    classic weak beat -- the upbeat into the next bar -- an accent. `minuet`,
    `sarabande` (3/4) and `hornpipe` (3/2) ship on this, and 24 modules read it.

    An odd bar UNDER-marks rather than guesses: 5/4 groups 2+3 or 3+2 and the
    bar alone cannot say which, so only its downbeat is claimed. That is the
    safe direction here -- a false accent invents dissonance faults, a missing
    one is merely permissive.

    This is the METRICAL hierarchy, not a genre's agogic accent. A sarabande
    leans on beat 2; that is a style fact for the genre to place, and it does not
    make beat 2 metrically strong."""
    beat_pos, off_beat = _beat_position(onset=onset, metre=metre)
    if off_beat:
        return False
    group: int = 3 if is_compound_metre(metre=metre) else 2
    if metre[0] % group:
        return beat_pos == 0
    return beat_pos % group == 0


def strong_beat_onsets_in_range(
    start: Fraction,
    end: Fraction,
    metre: tuple[int, int],
) -> list[Fraction]:
    """Return all metrical strong-beat onsets in [start, end): every onset of the metre's
    denominator unit that `is_strong_beat_onset` calls strong -- the one statement of where the
    accents fall. It used to step every second (simple) or third (compound) unit from each bar
    line, which is the alternation `is_strong_beat_onset` retired for an ODD simple bar: in 3/4
    and 3/8 it claimed beat 3, the upbeat, so a held second voice re-struck its chord there
    (`realizer.spun_request.window_strikes`)."""
    unit: Ticks = Ticks(1, metre[1])
    t: Ticks = -((-start) // unit) * unit          # the first unit onset at or after start
    result: list[Ticks] = []
    while t < end:
        if is_strong_beat_onset(t, metre):
            result.append(t)
        t += unit
    return result


def build_onset_list(durations: list[Fraction]) -> list[Fraction]:
    """Return cumulative onset positions for a duration sequence."""
    onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for dur in durations:
        onsets.append(pos)
        pos += dur
    return onsets


def degree_sounding_at(
    position: Fraction,
    onsets: list[Fraction],
    degrees: list[int],
) -> int:
    """Return the degree of the note sounding at *position*."""
    result_idx: int = 0
    for i, onset in enumerate(onsets):
        if onset <= position:
            result_idx = i
        else:
            break
    return degrees[result_idx]


def nearest_valid_duration(dur: Fraction) -> Fraction:
    """Return the valid duration closest to *dur*."""
    return min(VALID_DURATIONS, key=lambda v: abs(v - dur))


def split_to_valid(dur: Fraction) -> list[Fraction]:
    """Return *dur* as one or two valid durations summing exactly to *dur*."""
    if dur in VALID_DURATIONS:
        return [dur]
    for v in sorted(VALID_DURATIONS, reverse=True):
        remainder: Fraction = dur - v
        if remainder > Fraction(0) and remainder in VALID_DURATIONS:
            return [v, remainder]
    return [nearest_valid_duration(dur=dur)]


_SIMPLE_DENOMINATORS: tuple[int, ...] = (2, 4)
_TRIPLE_SIMPLE: tuple[int, int] = (3, 8)


def metre_class(metre: tuple[int, int]) -> str:
    """The metre's rhythmic class: `compound` (a dotted beat), `simple` (a denominator of 2 or 4),
    or `triple_simple` (3/8 -- one beat of three eighths, which is neither).

    Neutral theory, and it has to be: the canon rhythm MINE writes its tables keyed by this class
    and the subject composer READS them by it, so if the two computed it differently the composer
    would draw from a table built for another metre. It lived in `analysis.device.
    extract_canon_rhythm`, which made `counterpoint` import `analysis` -- an A009 inversion, since
    analysis produces `data/` and `docs/` and the engine consumes them. One function here, two
    readers, no edge (L017)."""
    if is_compound_metre(metre=metre):
        return "compound"
    if metre[1] in _SIMPLE_DENOMINATORS:
        return "simple"
    assert metre == _TRIPLE_SIMPLE, (
        f"metre {metre[0]}/{metre[1]} falls in no rhythm class: the classes are compound (a dotted "
        f"beat), simple (denominator 2 or 4) and triple_simple (3/8). Add its class to "
        f"theory.metre.metre_class before mining or composing a metre that carries it.")
    return "triple_simple"
