# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The realizer's one full-surface gate: ``check_piece`` at pair-gate strictness.

The method's authority is the SAME gate that certifies the complex. ``check_piece`` filtered to
``PAIR_GATE_HARD_KINDS`` is exactly the recipe ``counterpoint.certify`` uses (parallel perfects,
unprepared dissonance, masked resolution, exposed 2nd over a sustain, range,
literal repeat), and unconditional -- stricter than the piece-level error tier, so a surface
clean here also passes the E010 audition gate. ``check_piece`` is reused verbatim, never
modified; the realizer only reads the faults it names.

The gate reads HARD kinds only. W4's ``beat_octaves`` (octaves on consecutive beats with a voice
moving, a piece-level WARNING) is not in ``PAIR_GATE_HARD_KINDS``, so this gate never refuses a
woven surface for it: ``check_piece`` reports it as a warning, and pricing it inside the weave is
W8's, not this gate's.
"""
from checker.piece_checker import check_piece
from common.constants_piece import PAIR_GATE_HARD_KINDS
from common.domain import Note

Band = tuple[int, int]


def gate_faults(
    *, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band],
) -> list:
    """The surface's hard faults (``PAIR_GATE_HARD_KINDS`` only). Empty == admissible. Voices
    without a ``compass`` entry fall back to the checker's default range."""
    faults = check_piece(notes=notes, metre=metre, voice_ranges=compass)
    return [f for f in faults if f.kind in PAIR_GATE_HARD_KINDS]


def is_clean(*, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band]) -> bool:
    """True iff the surface carries no hard fault."""
    return not gate_faults(notes=notes, metre=metre, compass=compass)
