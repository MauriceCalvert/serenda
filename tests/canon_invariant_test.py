"""THE canon invariant, and its reject fixtures (finding #0136).

`canon_breaches` states the whole claim: voice 1 IS voice 0 shifted by the lock's
fixed distance and interval, EVERYWHERE. A checker that has never rejected proves
nothing, so every mutation below is a comes that deviates from its model by ONE
note -- in pitch, in time, in duration, by vanishing, by appearing -- and each must
fail. The last test composes the shipped genre and asserts the real thing is strict.

M010 / #0284 review-gate (E007): the `genre="canon"` below is CLEARED, not a hard-code to
parameterise. `canon` is a TECHNIQUE (M009/M010's exemption) -- strict imitation at a fixed
distance/interval -- and the invariant asserted here (the comes mechanically derived from the
dux) IS that technique. No other genre exhibits it, so parameterising over the roster is
meaningless and deleting would drop the invariant's only end-to-end coverage. Examined and kept.
"""

from dataclasses import replace
from fractions import Fraction

import pytest

from canon.canon_invariant import canon_breaches
from canon.canon_spans import CODA_BARS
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
    """The shipped genre: its BODY is strict by the invariant (the free cadential
    coda past body_end is exempt), and the whole is fault-clean by the checker."""
    result = compose(brief_dict={"genre": "canon", "seed": seed, "home_key": "C"},
                     output_dir=None, trace=False, humanise_profile=None)
    lock: CanonLock = result.brief.canon
    body_end: Fraction = (result.plan.total_bars - CODA_BARS) * Fraction(1)
    assert canon_breaches(
        notes=result.notes, lock=lock, bar_length=Fraction(1), body_end=body_end,
    ) == []
    # No HARD counterpoint fault (parallel perfect, unprepared dissonance, unrooted
    # arrival). `chord_not_stated` is excepted: a two-voice texture structurally
    # cannot always voice a full triad, and it is the system-wide harmonic-fabric
    # fault the operator has ruled must not be driven to zero -- not a canon defect.
    real_errors = [f for f in result.faults
                   if f.severity == "error" and f.kind != "chord_not_stated"]
    assert real_errors == [], real_errors
    # The cadential coda, specifically, introduces NO fault of any kind -- it is
    # chord-complete and parallel-free by construction (canon_line._build_coda).
    coda_errors = [f for f in result.faults
                   if f.severity == "error" and f.onset is not None
                   and f.onset >= body_end]
    assert coda_errors == [], coda_errors


@pytest.mark.parametrize("seed", [42, 13])
def check_composed_canon_closes_with_a_two_voice_cadence(seed: int) -> None:
    """The coda claim: the dux RE-ENTERS past the strict body and the final bar
    sounds BOTH voices, so the canon lands a cadence instead of the comes trailing
    off alone. Falsified by a canon whose tail is a lone line."""
    result = compose(brief_dict={"genre": "canon", "seed": seed, "home_key": "C"},
                     output_dir=None, trace=False, humanise_profile=None)
    total_bars: int = result.plan.total_bars
    body_end: Fraction = (total_bars - CODA_BARS) * Fraction(1)
    coda: list[Note] = [n for n in result.notes
                        if n.voice == 0 and n.onset >= body_end]
    assert coda, "the dux fell silent for the whole tail -- no cadential coda re-entry"
    final_bar: list[Note] = [n for n in result.notes
                             if n.onset >= (total_bars - 1) * Fraction(1)]
    assert {n.voice for n in final_bar} == {0, 1}, (
        "the final bar is not two voices -- the canon still ends on a lone line"
    )
