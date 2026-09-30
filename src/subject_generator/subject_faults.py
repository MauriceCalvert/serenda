"""The LISTENER-FAULT LEDGER of a subject line (subject_quality_first.md P1(d); rulings R5 and Q3, 2026-09-29).

Each entry is ONE sentence a listener said of a real row, made ONE boolean over the subject's pitch levels and
alterations. The ledger is the quality stratum of the library order (R5: a subject with no fault is listed
before any with one) and the stored judgement of a manifest row (its `faults`). It holds booleans only -- no
weight, no score, no count of flags, because no exchange rate between two listeners' faults exists (the
canon_select precedent).

- `restruck`: more than LIBRARY_LINE_RESTRIKE_MAX re-struck MIDI notes (counterpoint.line_restrikes).
- `within_a_third`: an ambitus of two diatonic steps or less -- the line never leaves a third.
- `one_pitch_half`: one MIDI pitch, an equal (level, alteration) pair, on at least half the notes.
- `sequenced_thrice`: some cell stated more than SEQUENCE_STATEMENTS_MAX times in sequence (theory.cell_sequence,
  run continuation excluded).

Each bound is operator-ruled (Q3, recorded under D018 as a bound, not a draw). A CHANGED PREDICATE TAKES A NEW
ID, so an id stored in a manifest never changes meaning; `stored_fault_disagreements` reports a stored judgement
that a live recount no longer gives, an id the ledger does not hold among them.
"""
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from fractions import Fraction
from typing import Any, NamedTuple

from common.constants import LIBRARY_LINE_RESTRIKE_MAX, SEQUENCE_STATEMENTS_MAX
from counterpoint.line_restrikes import restrikes, sounding_pitches
from theory.cell_sequence import longest_sequence_statements

# `within_a_third`'s bound: an ambitus of this many diatonic steps or fewer (a third) never leaves a third.
_THIRD_STEPS: int = 2
# `one_pitch_half`'s bound: the share of the notes one pitch may not reach.
_ONE_PITCH_SHARE: Fraction = Fraction(1, 2)


class Fault(NamedTuple):
    """One ledger entry: its stored id, the listener's sentence, who said it of which row, and its bound."""
    id: str
    sentence: str
    source: str
    bound: int | Fraction


FAULT_LEDGER: tuple[Fault, ...] = (
    Fault("restruck", "4 hammers", "the operator 2026-09-29, of prize_C_42_09 and prize_Am_42_57; Bob: 'restruck "
          "unison', 'stammered repeats'", LIBRARY_LINE_RESTRIKE_MAX),
    Fault("within_a_third", "The subject is not a subject", "Bob, of subject_C_0_24; a measured zero over 55 "
          "Bach true subjects (a small n)", _THIRD_STEPS),
    Fault("one_pitch_half", "the subject only has 2 notes", "the operator 2026-09-29, of prize_C_10_20",
          _ONE_PITCH_SHARE),
    Fault("sequenced_thrice", "a 3-note scale sequenced by thirds", "the operator 2026-09-29, of prize_C_82_00",
          SEQUENCE_STATEMENTS_MAX),
)
_KNOWN_IDS: frozenset[str] = frozenset(fault.id for fault in FAULT_LEDGER)


def _one_pitch_share(levels: Sequence[int], alteration: Sequence[int] | None) -> Fraction:
    """The share of the notes the line's commonest MIDI pitch sounds on."""
    commonest: int = Counter(sounding_pitches(levels, alteration)).most_common(1)[0][1]
    return Fraction(commonest, len(levels))


_Predicate = Callable[[Sequence[int], Sequence[int] | None, int | Fraction], bool]
_PREDICATES: Mapping[str, _Predicate] = {
    "restruck": lambda levels, alteration, bound: restrikes(levels, alteration) > bound,
    "within_a_third": lambda levels, _alteration, bound: max(levels) - min(levels) <= bound,
    "one_pitch_half": lambda levels, alteration, bound: _one_pitch_share(levels, alteration) >= bound,
    "sequenced_thrice": lambda levels, _alteration, bound: longest_sequence_statements(levels) > bound,
}
assert set(_PREDICATES) == _KNOWN_IDS, "every ledger id has exactly one predicate"


def subject_faults(*, pitch_levels: Sequence[int], alteration: Sequence[int] | None) -> tuple[str, ...]:
    """The ids of the ledger faults the subject line carries, in ledger order; () for a fault-free line."""
    assert pitch_levels, "a subject with no notes has no faults to judge -- the row is malformed at its source"
    return tuple(fault.id for fault in FAULT_LEDGER
                 if _PREDICATES[fault.id](pitch_levels, alteration, fault.bound))


def _disagreement(row: Mapping[str, Any]) -> str | None:
    """One manifest row's stored `faults` against a live recount of its subject line, or None when they agree."""
    stem: str = str(row.get("stem", "an unnamed row"))
    live: tuple[str, ...] = subject_faults(pitch_levels=row["subject_pitch_levels"],
                                           alteration=row.get("subject_alteration"))
    stored: object = row.get("faults")
    if stored is None:
        return f"{stem}: stores no faults; a live recount gives {list(live)}"
    assert isinstance(stored, list), f"{stem}: stored faults must be a list of ledger ids, got {stored!r}"
    unknown: list[str] = [fault for fault in stored if fault not in _KNOWN_IDS]
    if unknown:
        return (f"{stem}: stores {unknown}, which the ledger does not hold -- a changed predicate takes a new "
                f"id, so re-rank the frame; a live recount gives {list(live)}")
    if tuple(stored) != live:
        return f"{stem}: stores {stored}; a live recount gives {list(live)}"
    return None


def stored_fault_disagreements(*, rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """One line per manifest row whose stored `faults` a live recount does not give, in row order."""
    return [line for line in map(_disagreement, rows) if line is not None]
