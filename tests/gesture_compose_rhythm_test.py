"""The COMPOSER under a canon rhythm draw (spec S1.3/S2.3): a subject that holds a minim, that
arrives on the value it drew, and that breathes at its seam -- and still every Session-1 guarantee.

A stub `RhythmSource` pins the draw, so these fixtures assert what the COMPOSER does with an
envelope, not what the corpus happens to hold this week (E008).
"""

import random
from fractions import Fraction

from counterpoint.duration_window import DurationWindow, default_window
from common.constants import HEAD_RHYTHM_DISTINCTIVE
from counterpoint.gesture_close import TONIC_ARRIVAL, close
from counterpoint.gesture_compose import compose_subject
from counterpoint.gesture_rhythm import RhythmDraw
from counterpoint.gesture_legal import is_legal
from counterpoint.gesture_source import RESOLVED_LEAP, SCALE

_MINIM = Fraction(1, 2)
_SIXTEENTH = Fraction(1, 16)


class _Pinned:
    """A rhythm source that always draws the same envelope."""

    def __init__(self, drawn: RhythmDraw) -> None:
        self._drawn = drawn

    def draw(self, *, rng: random.Random) -> RhythmDraw:
        return self._drawn


def _minim_window() -> DurationWindow:
    return DurationWindow(longest=_MINIM, ratiospan=_SIXTEENTH / _MINIM)


def _held(*, rest_cells: int = 0) -> _Pinned:
    """A minim window, a minim breath and a minim arrival -- the corpus shape our subjects could
    not reach while the composer held the invention constants."""
    return _Pinned(RhythmDraw(window=_minim_window(), breath_cells=8, close_final_cells=8,
                              rest_cells=rest_cells))


def _compose(source, *, cls: str = SCALE, seed: int = 1000, bars: int = 2):
    # The canon family's close (the tonic alone) and head rhythm (distinctive): these fixtures pin the
    # canon rhythm envelope.
    return compose_subject(cls=cls, metre=(4, 4), n_bars=bars, home_key="C", opening_degree=1,
                           rng=random.Random(seed), rhythm=source, arrival_degrees=TONIC_ARRIVAL,
                           head_rhythm_policy=HEAD_RHYTHM_DISTINCTIVE,
                           # The canon route, as the comment above says -- a canon imitates its
                           # subject whole and spins no zone, so #0496's zone refusal is off and
                           # these fixtures keep pinning exactly the envelope they always did.
                           zones_must_spin=False)


# ---- the drawn envelope reaches the composed line ---------------------------------------------

def check_a_minim_draw_puts_a_minim_in_the_subject() -> None:
    subject = _compose(_held())
    assert subject is not None
    assert _MINIM in subject.durations, subject.durations
    assert sum(subject.durations) == Fraction(2)          # still budget-exact on the frame


def check_the_subject_still_arrives_on_the_tonic_on_its_largest_value() -> None:
    subject = _compose(_held())
    assert subject is not None
    assert subject.degrees[-1] == 1
    assert subject.durations[-1] == max(subject.durations)


def check_a_minim_subject_is_still_legal_and_keeps_truthful_zones() -> None:
    subject = _compose(_held())
    assert subject is not None
    assert is_legal(subject.degrees, subject.pitch_levels, subject.durations,
                    key="C", metre=(4, 4))
    zones = subject.zones
    assert 0 < zones.kopfmotiv_end <= zones.fortspinnung_end <= zones.kadenz_end
    assert zones.kadenz_end == len(subject.degrees)


def check_the_gesture_records_the_arrival_and_only_a_hold_it_built() -> None:
    """The provenance string is how a composed subject explains itself, so it reports what was
    BUILT: the arrival always, the hold only where the breath actually fitted the frame."""
    subject = _compose(_held())
    assert subject is not None
    assert "+close(1/2)" in subject.gesture
    held = Fraction(1, 2) in subject.durations[:-1]
    assert ("+hold(1/2)" in subject.gesture) == held


# ---- the breath's rest ------------------------------------------------------------------------

def _crotchet_breath(*, rest_cells: int) -> _Pinned:
    """A minim window but a CROTCHET breath, which fits a two-bar frame beside a minim arrival."""
    return _Pinned(RhythmDraw(window=_minim_window(), breath_cells=4, close_final_cells=8,
                              rest_cells=rest_cells))


def check_a_drawn_rest_shortens_only_the_breath_note() -> None:
    """The rest is a note stopping early, so exactly ONE note sounds less than its interval -- and
    the frame is unchanged, because a rest costs time the breath was already holding."""
    rested = [s for s in (_compose(_crotchet_breath(rest_cells=2), seed=seed)
                          for seed in range(1000, 1012)) if s is not None and s.sounding]
    assert rested, "no seed composed a subject that breathes; the rest channel is not reaching it"
    for subject in rested:
        short = [i for i, (snd, dur) in enumerate(zip(subject.sounding, subject.durations))
                 if snd < dur]
        assert len(short) == 1, "exactly the seam breath rests"
        i = short[0]
        assert subject.durations[i] == 4 * _SIXTEENTH
        assert subject.sounding[i] == 2 * _SIXTEENTH
        assert sum(subject.durations) == Fraction(2)


def check_no_rest_leaves_the_line_legato() -> None:
    """`sounding is None` is the legato meaning every subject had before the rest channel."""
    assert _compose(_held()).sounding is None


def check_the_invention_envelope_never_rests() -> None:
    pinned = _Pinned(RhythmDraw(window=default_window(), breath_cells=4, close_final_cells=4,
                                rest_cells=0))
    subject = _compose(pinned, cls=RESOLVED_LEAP)
    assert subject is not None and subject.sounding is None


# ---- the budget, not the truncation ----------------------------------------------------------

def check_a_breath_that_will_not_fit_is_skipped_rather_than_truncated() -> None:
    """A one-bar frame cannot hold a head, a sequence, a MINIM breath and a minim close at once.
    The breath is dropped whole -- nothing is shortened to make it fit (D008) -- and the provenance
    says so by not claiming a hold."""
    subject = _compose(_held(), bars=1)
    # Unconditional (2026-09-15): behind `if subject is not None` this passed when the composer
    # failed outright, the opposite of what it claims.
    assert subject is not None, "the one-bar frame must still compose; only the breath is dropped"
    assert sum(subject.durations) == Fraction(1)
    assert all(d <= _MINIM for d in subject.durations)
    assert "+hold" not in subject.gesture
    assert subject.sounding is None      # no breath, so nothing to rest


def check_the_close_arrival_is_the_drawn_value_and_the_lead_stays_a_crotchet() -> None:
    """`gesture_close.close` broadens to the DRAWN arrival; the notes approaching it do not, or the
    Kadenz would have nothing to broaden into."""
    notes = close(0, 1, 16, 8, arrival_degrees=TONIC_ARRIVAL, rng=random.Random(0))
    assert notes[-1][1] == 8                             # the arrival is the drawn minim
    assert all(cells <= 4 for _pl, cells in notes[:-1])  # the lead notes stay crotchets
    assert sum(cells for _pl, cells in notes) == 16
