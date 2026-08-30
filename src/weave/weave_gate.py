# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The realizer's one full-surface gate: ``check_piece`` at pair-gate strictness.

The method's authority is the SAME gate that certifies the complex. ``check_piece`` filtered to
``PAIR_GATE_HARD_KINDS`` is exactly the recipe ``counterpoint.certify`` uses (parallel perfects,
unprepared dissonance, masked resolution, exposed 2nd over a sustain, physical leap, range,
literal repeat), and unconditional -- stricter than the piece-level error tier, so a surface
clean here also passes the E010 audition gate. ``check_piece`` is reused verbatim, never
modified; the realizer only reads the faults it names.
"""
from checker.piece_checker import check_piece
from common.constants_piece import PAIR_GATE_HARD_KINDS
from common.domain import Note

Band = tuple[int, int]


def gate_faults(
    *, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band],
    max_leap: dict[int, int | None] | None = None,
) -> list:
    """The surface's hard faults (``PAIR_GATE_HARD_KINDS`` only). Empty == admissible. Voices
    without a ``compass`` entry fall back to the checker's default range. ``max_leap`` is the
    per-voice physical leap ceiling (the actuator's); None leaves the checker's default, so a
    deployment gate enforces the instrument's leap while a table gate (unbounded) does not."""
    faults = check_piece(notes=notes, metre=metre, voice_ranges=compass, voice_max_leap=max_leap)
    return [f for f in faults if f.kind in PAIR_GATE_HARD_KINDS]


def is_clean(*, notes: list[Note], metre: tuple[int, int], compass: dict[int, Band]) -> bool:
    """True iff the surface carries no hard fault."""
    return not gate_faults(notes=notes, metre=metre, compass=compass)
