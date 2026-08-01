"""THE canon invariant, and its reject fixtures (finding #0136).

`canon_breaches` states the whole claim: voice 1 IS voice 0 shifted by the lock's
fixed distance and interval, EVERYWHERE. A checker that has never rejected proves
nothing, so every mutation below is a comes that deviates from its model by ONE
note -- in pitch, in time, in duration, by vanishing, by appearing -- and each must
fail. The last test composes the shipped genre and asserts the real thing is strict.
"""

from dataclasses import replace
from fractions import Fraction

import pytest

from canon.canon_invariant import canon_breaches
from common.domain import Note
from common.domain_canon import CanonLock
from driver import compose

_LOCK: CanonLock = CanonLock(distance_bars=2, interval_semitones=-12)
_BAR: Fraction = Fraction(1)
_PITCHES: tuple[int, ...] = (60, 64, 67, 72, 71, 67, 64, 60)


def _strict() -> list[Note]:
    """A canon that IS strict: a dux, and its exact derivation."""
    dux: list[Note] = [
        Note(pitch=p, onset=Fraction(i, 4), duration=Fraction(1, 4),
             voice=0, degree=1, local_key="C")
        for i, p in enumerate(_PITCHES)
    ]
    comes: list[Note] = [
        replace(n, onset=n.onset + _LOCK.distance_bars * _BAR, voice=1,
                pitch=n.pitch + _LOCK.interval_semitones)
        for n in dux
    ]
    return dux + comes


def _breaches(notes: list[Note]) -> list:
    return canon_breaches(notes=notes, lock=_LOCK, bar_length=_BAR)


def check_strict_canon_has_no_breach() -> None:
    assert _breaches(_strict()) == []


def check_comes_off_by_a_semitone_is_rejected() -> None:
    """REJECT: one comes note a semitone away -- the deviation the finding names."""
    notes: list[Note] = _strict()
    notes[-3] = replace(notes[-3], pitch=notes[-3].pitch + 1)
    breaches = _breaches(notes)
    assert len(breaches) == 2, breaches
    assert "never states" in breaches[0].detail or "never sang" in breaches[0].detail


def check_comes_off_by_a_beat_is_rejected() -> None:
    """REJECT: the right pitch at the wrong distance is not a canon."""
    notes: list[Note] = _strict()
    notes[-1] = replace(notes[-1], onset=notes[-1].onset + Fraction(1, 4))
    assert len(_breaches(notes)) == 2


def check_comes_with_a_changed_duration_is_rejected() -> None:
    """REJECT: strict imitation copies the rhythm too."""
    notes: list[Note] = _strict()
    notes[-2] = replace(notes[-2], duration=Fraction(1, 8))
    assert len(_breaches(notes)) == 2


def check_dropped_comes_note_is_rejected() -> None:
    """REJECT: a comes that falls silent for one note."""
    notes: list[Note] = _strict()
    del notes[-4]
    breaches = _breaches(notes)
    assert len(breaches) == 1 and "never states" in breaches[0].detail


def check_extra_comes_note_is_rejected() -> None:
    """REJECT: a comes that sounds something the dux never sang."""
    notes: list[Note] = _strict()
    notes.append(replace(notes[-1], onset=Fraction(7, 2), pitch=53))
    breaches = _breaches(notes)
    assert len(breaches) == 1 and "never sang" in breaches[0].detail


@pytest.mark.parametrize("seed", [42, 13])
def check_composed_canon_is_strict_and_clean(seed: int) -> None:
    """The shipped genre: strict by the invariant, and fault-clean by the checker."""
    result = compose(brief_dict={"genre": "canon", "seed": seed, "home_key": "C"},
                     output_dir=None, trace=False, humanise_profile=None)
    lock: CanonLock = result.brief.canon
    assert canon_breaches(
        notes=result.notes, lock=lock, bar_length=Fraction(1),
    ) == []
    assert [f for f in result.faults if f.severity == "error"] == []
