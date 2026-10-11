"""The executor's local gate judges a block by the faults it ADDS to its window (`weave_window_faults.added_faults`): a fault
the window's own cut produces in the prefix -- a prepared dissonance at its left edge read as unprepared, published
B_007's bar-7 C#5/G4 -- is in the window with and without the block and never refuses it; a fault the block causes
does. The gate and the veto are stubbed to report a fault at every marked pitch, so the rule is tested alone."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

import pytest

from weave import weave_window_faults
from weave.weave_complex import example_a
from weave.weave_note import Placed

EDGE, BAD, CLEAN = 61, 62, 60


@dataclass(frozen=True)
class _Fault:
    kind: str
    onset: Fraction
    voices: tuple[int, ...]


def _note(pitch: int, onset: Fraction, voice: int = 0) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=Fraction(1, 4), voice=voice, degree=1, role="S", prov="fixture")


@pytest.fixture
def stubbed(monkeypatch: pytest.MonkeyPatch) -> None:
    def gate(*, notes, metre, compass, relaxed=frozenset(), cadences=()):
        return [_Fault("unprepared_dissonance", n.onset, (n.voice,)) for n in notes if n.pitch in (EDGE, BAD)]
    monkeypatch.setattr(weave_window_faults, "gate_faults", gate)
    monkeypatch.setattr(weave_window_faults, "veto_faults", lambda *, notes, metre, veto: ())


def check_a_fault_already_in_the_window_does_not_refuse_a_clean_block(stubbed: None) -> None:
    """MUST ADMIT: the prefix's edge fault is there with or without the block (the old gate refused here)."""
    prefix = [_note(EDGE, Fraction(1))]
    assert not weave_window_faults.added_faults(example_a(), prefix, [_note(CLEAN, Fraction(2))], {}, ())


def check_a_fault_the_block_adds_refuses_it(stubbed: None) -> None:
    """MUST REJECT: the block's own fault is new to the window."""
    prefix = [_note(EDGE, Fraction(1))]
    assert weave_window_faults.added_faults(example_a(), prefix, [_note(BAD, Fraction(2))], {}, ())


def check_a_fault_on_a_prefix_note_the_block_causes_refuses_it(stubbed: None, monkeypatch: pytest.MonkeyPatch) -> None:
    """MUST REJECT: a fault reported EARLIER than the block (a prefix dissonance the block leaves badly) is new to
    the window and refuses, though it sits before the block's onset."""
    def gate(*, notes, metre, compass, relaxed=frozenset(), cadences=()):
        bad_after = any(n.pitch == BAD for n in notes)
        return [_Fault("masked_resolution", n.onset, (n.voice,)) for n in notes if n.pitch == EDGE and bad_after]
    monkeypatch.setattr(weave_window_faults, "gate_faults", gate)
    prefix = [_note(EDGE, Fraction(1))]
    assert weave_window_faults.added_faults(example_a(), prefix, [_note(BAD, Fraction(2))], {}, ())
    assert not weave_window_faults.added_faults(example_a(), prefix, [_note(CLEAN, Fraction(2))], {}, ())


def check_the_context_is_read_once_per_prefix_and_never_admits_a_new_fault(
        stubbed: None, monkeypatch: pytest.MonkeyPatch) -> None:
    """MUST REJECT: with the context's faults remembered from a clean candidate, a later candidate's own fault still
    refuses it; and the context alone is gated once for the station, not once per candidate."""
    reads: list[int] = []
    real = weave_window_faults.window_faults

    def counted(cx, window, cadences, grid=None):
        reads.append(len(window))
        return real(cx, window, cadences, grid)
    monkeypatch.setattr(weave_window_faults, "window_faults", counted)
    prefix, known = [_note(EDGE, Fraction(1))], {}
    assert not weave_window_faults.added_faults(example_a(), prefix, [_note(CLEAN, Fraction(2))], known, ())
    assert weave_window_faults.added_faults(example_a(), prefix, [_note(BAD, Fraction(2))], known, ())
    assert not weave_window_faults.added_faults(example_a(), prefix, [_note(CLEAN, Fraction(2), voice=1)], known, ())
    assert reads.count(len(prefix)) == 1, reads


def check_a_block_running_into_a_sounding_part_is_refused_not_asserted() -> None:
    """MUST REJECT: a block note in a part the prefix still sounds (fugue4 Dm 5, one harpsichordist: a stretto follower
    on bar 17's last beat ran into the bar-18 entry in the same part) is a fault the gate refuses, never the surface
    invariant's assertion; the same note after the prefix's note ends is admitted."""
    held = Placed(pitch=CLEAN, onset=Fraction(1), duration=Fraction(1, 2), voice=0, degree=1, role="S", prov="held")
    into = weave_window_faults.added_faults(example_a(), [held], [_note(CLEAN, Fraction(5, 4))], {}, ())
    assert {k[0] for k in into} == {"voice_overlap"}, into
    assert not weave_window_faults.added_faults(example_a(), [held], [_note(CLEAN, Fraction(3, 2))], {}, ())
