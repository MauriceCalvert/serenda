"""Check the deployed seating of a certified counterpoint statement."""

from common.constants_piece import PAIR_GATE_HARD_KINDS
from common.domain import Note


def statement_seat_is_clean(
    *, notes: list[Note], metre: tuple[int, int], voice_ranges: dict[int, tuple[int, int]],
) -> bool:
    """Apply the same certificate to an explicitly seated statement on another instrument."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    faults = check_piece(notes=notes, metre=metre, voice_ranges=voice_ranges, pairs=PAIR_DEFAULT)
    return not any(f.kind in PAIR_GATE_HARD_KINDS for f in faults)
