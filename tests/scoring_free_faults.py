"""The scoring-free piece check the checker tests run (nvoice_parts.md S10.6 item 159, restated 2026-09-30).

The checker holds no instrument: every voice `check_piece` judges is bounded by its caller. A test checking notes
no scoring seats bounds each voice it does not bound itself by the default binding's body compass
(`driver_capability.default_voice_ranges`, the harpsichord's, read from data) -- exactly the range the checker's
retired default gave -- on the scoring-free pair input `PAIR_DEFAULT`. One statement of that for every test (A007).
"""
from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from checker.piece_checker_faults import PieceFault
from common.domain import Note
from driver_capability import default_voice_ranges


def scoring_free_faults(notes: list[Note], metre: tuple[int, int], **kwargs: object) -> list[PieceFault]:
    """`check_piece(notes, metre, pairs=PAIR_DEFAULT, **kwargs)`, each voice the caller's `voice_ranges` (if any)
    leaves unbounded bounded by the default binding's body compass. A caller naming its OWN pair input (a formation's
    scope, a stand-in a must-reject hands in) gets its `voice_ranges` passed as it stated them: only the scoring-free
    input ever took a default, so no other one gains one here."""
    pairs = kwargs.pop("pairs", PAIR_DEFAULT)
    stated = kwargs.pop("voice_ranges", None)
    if pairs is not PAIR_DEFAULT:
        return check_piece(notes, metre, voice_ranges=stated, pairs=pairs, **kwargs)
    assert stated is None or isinstance(stated, dict), f"voice_ranges must be a dict or None, got {stated!r}"
    ranges: dict[int, tuple[int, int]] = {**default_voice_ranges(notes), **(stated or {})}
    return check_piece(notes=notes, metre=metre, voice_ranges=ranges, pairs=PAIR_DEFAULT, **kwargs)
