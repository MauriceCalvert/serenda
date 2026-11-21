# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Whole-octave seating of a voice stack onto the keyboard (design S8).

The demonstration renderer (midi.subject_demo / midi.triple_demo) and the triple CERTIFIER
(counterpoint.certify) must seat a re-ordered stack of lines the SAME way, so the certified
arrangement is the rendered arrangement -- one source, as the 2-voice profile is. This module
owns that geometry, in a neutral home both packages already reach through ``theory``:

seat each line on ITS OWN clef centre by WHOLE octaves (interval classes preserved, so an
octave-invertible complex stays clean) -- the lowest on the bass centre, the highest on the
treble centre, the middle voices spread between. The centres are ~10 semitones apart, so the
lines interpenetrate about an octave -- exactly the corpus tessitura (nvoice_cs2_source.md sec
1: register separation is TESSITURA, not ambitus; the three central bands hold while ranges
interpenetrate ~an octave), NOT disjoint staves.

Seating each line on its own clef is the F7 register-overflow fix AT SOURCE (design S8 finding
8c.1): the old bottom-up seat anchored only the bottom and drove every upper voice toward the
treble, clearing the top line into the attic (prize02 reached F7); anchoring each line to its
own clef keeps the whole stack on the compass with no post-hoc clamp and no forced separation.

``counterpoint`` reaches this through ``theory`` (already a dependency of ``certify``); it must
NOT import the demo renderer for the seating.
"""
from dataclasses import replace
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import Note
from theory.harmony_realise import realise_statement_voices

# Clef centres (middle-line MIDI): treble = B4, bass = D3.
TREBLE_CENTRE: int = 71
BASS_CENTRE: int = 50

# The octave the TOP line of a stack is initially placed at (top-to-bottom, each position one
# octave lower) before the median re-seat. This only pre-separates the lines so the median
# ordering matches the intended top-to-bottom order; stack_octave_shifts then re-seats them.
_TOP_OCT: int = 4


def median(xs: list[int]) -> float:
    """The median of an odd list, or the mean of the two middle values of an even one."""
    s: list[int] = sorted(xs)
    n: int = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2  # lawcheck: L028 mean of two MIDI pitches, same unit


def octave_shifts_in_compass(*, pitches: list[int], compass: tuple[int, int]) -> range:
    """All whole-octave shifts that keep a complete line in its actuator range."""
    low, high = compass
    octave = PIECE_OCTAVE_SEMITONES
    floor = low - min(pitches)
    return range(-(-floor // octave) * octave, high - max(pitches) + 1, octave)


def best_shift(pitches: list[int], centre: float) -> int:
    """The whole-octave shift bringing *pitches* nearest *centre* (the mean displacement toward
    the centre, rounded to whole octaves)."""
    s: float = sum(centre - m for m in pitches) / len(pitches)
    return 12 * round(s / 12)


def _position_centres(n: int) -> list[float]:
    """The clef centre each rank of an n-voice stack seats to, low->high: the lowest on the
    bass centre, the highest on the treble centre, the rest evenly spaced between. For n == 2
    this is exactly the two-voice [bass, treble] seating; n == 3 gives [bass, mid, treble]."""
    if n == 1:
        return [(BASS_CENTRE + TREBLE_CENTRE) / 2]  # lawcheck: L028 midpoint of two MIDI centres, same unit
    return [BASS_CENTRE + (TREBLE_CENTRE - BASS_CENTRE) * i / (n - 1) for i in range(n)]


def stack_octave_shifts(*, pitches_by_key: dict[int, list[int]]) -> dict[int, int]:
    """Assign each keyed line a whole-octave shift that seats it on ITS OWN clef centre (the F7
    register-overflow fix at source, design S8 finding 8c.1). Keys are opaque (a demo channel,
    or a register position). Order the lines low->high by median and seat rank i on the i-th
    clef centre (bass..treble): the top line is anchored near the treble, so a tall stack never
    runs off the keyboard's top -- no post-hoc clamp. The lines are left to interpenetrate about
    an octave (the corpus tessitura, sec 1); their central bands stay ordered because each is
    seated to its own clef."""
    ordered: list[int] = sorted(pitches_by_key, key=lambda k: (median(pitches_by_key[k]), k))
    centres: list[float] = _position_centres(len(ordered))
    return {k: best_shift(pitches_by_key[k], centres[rank]) for rank, k in enumerate(ordered)}


def seat_triple(
    *, lines: list[tuple[list[int], list[Fraction], list[int]]],
    order: tuple[int, ...], key: str, metre: tuple[int, int],
    alterations: list[list[int] | None] | None = None,
) -> list[Note]:
    """Realise the *lines* seated in *order* (line ids top-to-bottom) and return the Notes with
    voice == REGISTER POSITION (0 = top) and pitch == the per-clef stack seating. Each
    line is (degrees, durations, pitch_levels), indexed by line id. The certifier reads voice
    as the register position (so its crossing/vertical checks read the stack); the demo
    renderer maps the position back to its line for per-line track and velocity.

    *alterations* is an optional per-LINE-ID list (parallel to *lines*) of chromatic deltas --
    the solver's raised leading tone -- so the seated stack SOUNDS what the solver wrote; None
    (the compose weave path) is byte-identical to before."""
    voices = [(lines[o][0], lines[o][1], lines[o][2], _TOP_OCT - pos,
               alterations[o] if alterations is not None else None)
              for pos, o in enumerate(order)]
    notes: list[Note] = realise_statement_voices(voices=voices, key=key, metre=metre)
    by_pos: dict[int, list[int]] = {
        pos: [n.pitch for n in notes if n.voice == pos] for pos in range(len(order))}
    shifts: dict[int, int] = stack_octave_shifts(pitches_by_key=by_pos)
    return [replace(n, pitch=n.pitch + shifts[n.voice]) for n in notes]
