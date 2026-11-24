"""The `.note`/`.mid` output primitives: the lowered note event + pitch naming.

`NoteEvent` is the value type the output writers (`exordium_writer`, the engine's
`subject_writer`) emit and the buffer-writer test fakes independently serialise;
`midi_name` renders the `.note` pitch column and `note_decimal` the offset /
duration columns (losslessly, unlike a fixed `%.4f`). They live in `common` (the
infra base) so neither the output writers nor `common.testing.fakes` reach into
the `subject_generator` engine for them (the former misfiling). Fields and order are
identical to the old `subject_writer._Event` / `_midi_name`, so this is a drop-in
relocation; `midi_name` spells with `common.constants.PITCH_CLASS_NAMES` (this module's
own `NOTE_NAMES` copy was merged there, L002).
"""
from fractions import Fraction
from typing import NamedTuple

from common.constants import PITCH_CLASS_NAMES


class NoteEvent(NamedTuple):
    onset:    Fraction
    duration: Fraction
    pitch:    int
    channel:  int
    velocity: int


def midi_name(midi: int) -> str:
    """Note name string e.g. 'C4' for MIDI 60."""
    return f"{PITCH_CLASS_NAMES[midi % 12]}{midi // 12 - 1}"


def note_decimal(value: Fraction) -> str:
    """Exact decimal string for a `.note` offset/duration, so a reader's
    `Fraction(text)` (`checker.note_stream_reader`) recovers it exactly and `float(text)`
    (Composer) parses it. A fixed `%.4f` truncated 1/32 = 0.03125 to '0.0312'
    (finding 0147); this is the writer, so it must never forbid a finer grid.

    The engraving grid is dyadic (`constants_duration.LEGAL_GRID`, 1/32 since the
    demisemiquaver was reinstated on 2026-08-03; 1/16 before), so every value is
    n / 2**k and has the finite exact decimal (n * 5**k) / 10**k -- built here by
    integer arithmetic (never `float`, which would truncate or go scientific). A
    non-dyadic value has no finite decimal, so it is rejected rather than silently
    truncated: fix the composition grid at its source."""
    decimal_odd_factor: int = 5           # 10 == 2 * 5, so n/2**k == n*5**k / 10**k
    numerator: int = value.numerator
    denominator: int = value.denominator
    assert (denominator & (denominator - 1)) == 0, (
        f"note_decimal: {value} has non-power-of-two denominator {denominator}; "
        f".note offsets/durations must lie on a dyadic grid -- fix at source")
    places: int = denominator.bit_length() - 1          # denominator == 2**places
    if places == 0:
        return str(numerator)
    padded: str = str(abs(numerator) * decimal_odd_factor ** places).rjust(
        places + 1, "0")
    sign: str = "-" if numerator < 0 else ""
    return f"{sign}{padded[:-places]}.{padded[-places:]}"
