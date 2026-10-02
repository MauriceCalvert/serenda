# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The plan-versus-surface part kinds (`checker.piece_checker_handoffs`, T1d.2g; nvoice_parts.md S5.4).

`unmarked_handoff`: a planned `entry` rest the incoming part keeps passes; one it sounds inside is REJECTED.
`part_never_leads`: on a rotation-law plan a part with no two-bar run as the part with strictly the most onsets is
REJECTED; a part leading two bars passes; a shared bar between the same lead is absorbed into its turn (NPC S5); with
no rotation owners nothing is read.
"""
from fractions import Fraction

from checker.piece_checker_handoffs import handoff_faults, leads_by_bar, tenured_parts
from common.domain import Note
from common.domain_presence import PresenceRest

_E = Fraction(1, 8)
_METRE = (4, 4)


def _run(voice: int, bar: int, count: int, pitch: int = 60) -> list[Note]:
    """``count`` eighths in ``voice`` from the start of 1-based ``bar``."""
    return [Note(pitch=pitch, onset=(bar - 1) + i * _E, duration=_E, voice=voice, degree=1) for i in range(count)]


def _held(voice: int, bar: int, pitch: int = 48) -> list[Note]:
    return [Note(pitch=pitch, onset=Fraction(bar - 1), duration=Fraction(1), voice=voice, degree=1)]


_REST = PresenceRest(part=1, start=Fraction(3, 4), end=Fraction(1), cause="entry")


def check_a_kept_entry_rest_passes_and_a_broken_one_is_rejected() -> None:
    kept = _run(1, 1, 6) + _run(1, 2, 8)   # bar 1: six eighths, silent from beat 4
    broken = _run(1, 1, 8) + _run(1, 2, 8)  # bar 1 runs through the planned rest
    assert not handoff_faults(notes=kept, metre=_METRE, rests=(_REST,), owners={})
    faults = handoff_faults(notes=broken, metre=_METRE, rests=(_REST,), owners={})
    assert [(f.kind, f.voices) for f in faults] == [("unmarked_handoff", (1,))]


def check_the_onset_lead_and_its_tenure() -> None:
    notes = _run(0, 1, 8) + _held(1, 1) + _run(0, 2, 8) + _held(1, 2) + _run(1, 3, 8) + _held(0, 3)
    assert leads_by_bar(notes=notes, metre=_METRE) == {1: 0, 2: 0, 3: 1}
    assert tenured_parts({1: 0, 2: 0, 3: 1}) == {0}
    assert tenured_parts({1: 1, 2: None, 3: 1}) == {1}, "a shared bar between one lead is absorbed"
    assert tenured_parts({1: 0, 2: None, 3: 1}) == set(), "a shared bar between two leads belongs to neither"


def check_a_part_that_never_leads_is_rejected_on_a_rotation_plan_only() -> None:
    both = (_run(0, 1, 8) + _held(1, 1) + _run(0, 2, 8) + _held(1, 2)
            + _run(1, 3, 8) + _held(0, 3) + _run(1, 4, 8) + _held(0, 4))
    one = _run(0, 1, 8) + _held(1, 1) + _run(0, 2, 8) + _held(1, 2) + _run(1, 3, 8) + _held(0, 3)
    owners = {1: 0, 2: 0, 3: 1, 4: 1}
    assert not handoff_faults(notes=both, metre=_METRE, rests=(), owners=owners)
    faults = handoff_faults(notes=one, metre=_METRE, rests=(), owners=owners)
    assert [(f.kind, f.voices) for f in faults] == [("part_never_leads", (1,))]
    assert not handoff_faults(notes=one, metre=_METRE, rests=(), owners={}), "no rotation plan, nothing read"
