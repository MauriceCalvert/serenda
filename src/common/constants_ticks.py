"""The tick grid: the integer lattice ``common.ticks.Ticks`` keeps a whole-note-unit value on.

960 ticks per crotchet (the operator's sketch, 2026-10-08), so TICKS_PER_WHOLE = 3840 =
2^8 * 3 * 5: every dyadic value down to 1/256, every triplet and quintuplet subdivision of
those, and every dotted or double-dotted value of either is an integer tick count. The
composition vocabulary (``constants_duration.VALID_DURATIONS``, floor 1/32), the cadence
retrieval grid (1/192) and the subject lattice (1/16) all sit on it. A value OFF the grid
(1/7, 1/9, 0.1) is refused at construction (``ticks_identity.ticks_of``): a duration the grid
cannot carry is a bug, never a rounding.

Not the MIDI writer's PPQ (``midi.subject_writer_shared.TICKS_PER_QUARTER`` = 480, the file's
own resolution) and not the corpus lattice (``canonical_constants.GRID_FINE`` = 23040): those
are IO resolutions; this is the engine's arithmetic grid.

The hash constants reproduce CPython's rational hash (``fractions._hash_algorithm``) so a
``Ticks`` hashes exactly as the equal ``Fraction``: the modular inverse of the GRID stands in
for the per-value inverse of the reduced denominator, the same residue because the grid is a
multiple of every reduced denominator. The modulus is asserted against the running
interpreter at import, so a build with another hash width fails loudly rather than hashing
differently from ``Fraction``.
"""
import sys

TICKS_PER_QUARTER: int = 960
QUARTERS_PER_WHOLE: int = 4
TICKS_PER_WHOLE: int = TICKS_PER_QUARTER * QUARTERS_PER_WHOLE

HASH_MODULUS: int = 2**61 - 1          # sys.hash_info.modulus on a 64-bit CPython
TICKS_PER_WHOLE_INVERSE: int = pow(TICKS_PER_WHOLE, -1, HASH_MODULUS)
HASH_RESERVED: int = -1                # CPython keeps -1 as its error marker ...
HASH_SUBSTITUTE: int = -2              # ... and returns -2 for a hash that would be -1

assert sys.hash_info.modulus == HASH_MODULUS, (
    f"this interpreter hashes rationals modulo {sys.hash_info.modulus}, not {HASH_MODULUS}: "
    "common.ticks cannot reproduce Fraction's hash here"
)
