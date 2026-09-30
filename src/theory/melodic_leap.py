"""Interval QUALITY in one melodic line: which intervals are altered, which leaps are clean (the authority;
subject_quality_first.md addendum A3, 2026-09-29).

An interval is read two ways at once: its DIATONIC size, the pitch-level delta (1 a second, 2 a third ... 7 an
octave: the generic interval), and its CHROMATIC size, the realised MIDI delta in semitones. It is ALTERED --
augmented or diminished -- when the chromatic size is not one of the generic interval's unaltered sizes (perfect
unison, fourth, fifth and octave; major or minor second, third, sixth and seventh), or its direction disagrees
with the diatonic one; a compound interval is judged as its simple interval plus whole octaves. So the tritone
is altered both ways (an augmented fourth, a diminished fifth), and so is the augmented second of a raised
leading tone reached from a natural sixth.

A CLEAN interval is a step or a CLEAN LEAP -- a third, a perfect fourth, a perfect fifth, a sixth or an octave --
and never altered: never a seventh, never augmented or diminished, never wider than an octave. The library's
spin operations enter by one (the seam predicate, counterpoint.spin_seam), and so do the close's lead and final.

LISTENER-NAMED BOUND (D018/E007), stricter than Bach by design, under the operator's delegation of his ear to
Bob (2026-09-21). Bob: "figures restarted by a drop of a seventh", "falls off a ledge to start again lower",
and the sour leaps at a restart; Bach restarts by an unclean seam in 4.0-6.7% of his restart seams, and is
dissonant from head into restatement in 0-2%. Leaps INSIDE a figure are not held to it (Bach: a seventh or
more in 35.8% of subjects). The falsifiable half is tests/theory/melodic_leap_test.py's must-reject fixtures.

`altered` is the one test of an augmented or diminished interval. counterpoint.gesture_legal keeps its own
augmented-second refusal (the canons' closed composer, untouched); on every step a realised line can take (one
to three semitones, in the step's direction) the two agree, which tests/theory/melodic_leap_test.py pins
within one run (A007).
"""
# The generic intervals as pitch-level distances.
SECOND, THIRD, FOURTH, FIFTH, SIXTH, SEVENTH, OCTAVE = 1, 2, 3, 4, 5, 6, 7
CLEAN_LEAPS: frozenset[int] = frozenset({THIRD, FOURTH, FIFTH, SIXTH, OCTAVE})

# The unaltered chromatic sizes of each simple generic interval, in semitones.
_UNALTERED: dict[int, frozenset[int]] = {
    0: frozenset({0}), SECOND: frozenset({1, 2}), THIRD: frozenset({3, 4}), FOURTH: frozenset({5}),
    FIFTH: frozenset({7}), SIXTH: frozenset({8, 9}), SEVENTH: frozenset({10, 11}), OCTAVE: frozenset({12}),
}
_OCTAVE_SEMITONES: int = 12


def altered(*, levels: int, semitones: int) -> bool:
    """True when the interval of *levels* diatonic steps and *semitones* semitones (both signed, later minus
    earlier) is augmented or diminished: its size is no unaltered size of its generic interval, or it moves
    the other way from its letters."""
    size: int = abs(levels)
    moved: int = semitones if levels >= 0 else -semitones
    octaves, simple = divmod(size, OCTAVE)   # a diatonic octave reduction: an identity, not a clock
    if octaves and not simple:
        octaves, simple = octaves - 1, OCTAVE
    return moved - octaves * _OCTAVE_SEMITONES not in _UNALTERED[simple]


def clean(*, levels: int, semitones: int) -> bool:
    """True when the interval is a step or a clean leap (a third, perfect fourth, perfect fifth, sixth or
    octave), unaltered: never a unison, a seventh, an augmented or diminished interval, or wider than an
    octave."""
    size: int = abs(levels)
    return (size == SECOND or size in CLEAN_LEAPS) and not altered(levels=levels, semitones=semitones)
