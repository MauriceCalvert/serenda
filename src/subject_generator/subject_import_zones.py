# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""How many opening notes an IMPORTED subject's head holds (import step 4).

A composed subject's zones are TRUTHFUL -- the composer built head, spin and close, so it knows
where each ends (counterpoint.gesture_compose). An imported subject carries no such record, and
the whole split is recovered downstream from ONE number, the head's note count
(`counterpoint.pair_export.subject_zones`, which a manifest row stores as `kopfmotiv_notes`). So
this module supplies that number and nothing else.

It is a DERIVATION, not a measurement: no corpus table says where a head ends in an arbitrary
line (the mined head tables are taken at a fixed note count, counterpoint.head). The rule is that
a head ARRIVES on its longest note -- "1/8 1/8 1/8 1/4" is a four-note head -- bounded by
HEAD_MAX_NOTES, the operator's own ceiling on a catchy opening handful of notes (ruling
2026-08-17). When the rhythm gives NO such signal (a line that opens with its longest notes, or
one of a single value), nothing new is invented: the fallback is `subject_zones`' own
n-proportional split, already the authority for a line no composer zoned. The import tool's
`--head-notes` overrides both, and the override is the last word -- the operator wrote the
subject and knows where its head ends.

The number is not bookkeeping. `counterpoint.answer.derive_answer_type` reads the head to decide
whether the answer is TONAL or REAL, so moving the head boundary can change the answer the piece
sounds.
"""
from fractions import Fraction

from counterpoint.head import HEAD_MAX_NOTES
from counterpoint.pair_export import subject_zones

# A head is at least an interval -- two notes; below that there is no shape to imitate.
_MIN_HEAD_NOTES: int = 2


def head_notes(*, durations: tuple[Fraction, ...]) -> int:
    """The derived head note count for a line of these durations: up to and including the first
    note longer than every note before it, or `subject_zones`' own proportional split when no note
    is. Bounded to [_MIN_HEAD_NOTES, HEAD_MAX_NOTES] and kept strictly inside the line, so the spin
    and close zones are never empty."""
    ceiling: int = min(HEAD_MAX_NOTES, len(durations) - 1)
    assert ceiling >= _MIN_HEAD_NOTES, (
        f"a {len(durations)}-note line is too short to hold a head and a close; an imported "
        f"subject needs at least {_MIN_HEAD_NOTES + 1} notes")
    arrivals: list[int] = [i + 1 for i in range(1, len(durations))
                           if durations[i] > max(durations[:i])]
    unsignalled: int = subject_zones(len(durations), head_notes=None).kopfmotiv_end
    return min(ceiling, max(_MIN_HEAD_NOTES, arrivals[0] if arrivals else unsignalled))
