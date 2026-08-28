"""Unit tests for the R3.1 inner-voice feature calculators (feature_calc_inner.py).

Pure functions over synthetic `Row` lists -- no corpus DB, so they run in a worktree
(unlike features_test.py, which reads canonical.db). Each measurement ships a positive and
a negative case (E004), and the register-separation measure ships the exact "bad music" it
must catch: an inner voice that climbs into the lead's register (nvoice_perceptual_target.md
sec 1.1 -- "never pull a follower into the lead's register").
"""
from __future__ import annotations

from analysis.io.corpus_reader import Row
from analysis.features.feature_calc_inner import (
    inner_notes, register_bands, running_currency, tacet_profile,
)

_16TH: float = 0.0625
_QUARTER: float = 0.25


def _row(midi: int, *, bar: int = 1, offset: float = 0.0, duration: float = _QUARTER,
         track: str = "0") -> Row:
    return Row(offset=offset, midi=midi, duration=duration, track=track, bar=bar,
               beat=0.0, pitch="x")


def _stream(midis: list[int], *, bar: int = 1, duration: float = _QUARTER,
            track: str = "0") -> list[Row]:
    return [_row(m, bar=bar, offset=float(i), duration=duration, track=track)
            for i, m in enumerate(midis)]


# ---- inner_notes: the complement of the outer pair -----------------------------


def check_inner_notes_returns_the_middle_stream() -> None:
    treble = _stream([72, 74], track="t")
    inner = _stream([60, 62], track="i")
    bass = _stream([48, 50], track="b")
    vs = {"t": treble, "i": inner, "b": bass}
    got = inner_notes(vs, treble, bass)
    assert [r.midi for r in got] == [60, 62], "inner is the stream that is neither treble nor bass"


def check_a_two_stream_window_has_no_inner() -> None:
    """REJECT an inner voice where there is none: a 2-stream window is the outer pair only,
    so the inner is empty and every inner field must fall to its withheld default."""
    treble = _stream([72, 74], track="t")
    bass = _stream([48, 50], track="b")
    assert inner_notes({"t": treble, "b": bass}, treble, bass) == []


# ---- register_bands (sec 1.1 register separation) ---------------------------------


def check_register_bands_clean_separation_scores_zero_overlap() -> None:
    treble = _stream([72, 74])
    inner = _stream([60, 63])
    bass = _stream([48, 50])
    mean, rng, tov, bov = register_bands(inner, treble, bass)
    assert mean == 61.5 and rng == 3
    assert tov == 0 and bov == 0, "inner sits clear between the outer bands"


def check_register_bands_flags_an_inner_climbing_into_the_lead() -> None:
    """The negative-musical case: an inner note at 73 reaches ABOVE the treble's floor (72),
    so the bands cross -- the exact sec 1.1 fault ('never pull a follower into the lead's
    register'). The overlap must be positive and equal the incursion (73 - 72 = 1)."""
    treble = _stream([72, 76])
    inner = _stream([60, 73])   # 73 pokes into the treble band
    bass = _stream([48, 50])
    _mean, _rng, tov, bov = register_bands(inner, treble, bass)
    assert tov == 1, "inner_treble_overlap must catch the incursion into the lead's register"
    assert bov == 0


def check_register_bands_flags_an_inner_dipping_into_the_bass() -> None:
    treble = _stream([72, 74])
    inner = _stream([49, 63])   # 49 dips below the bass ceiling (50)
    bass = _stream([46, 50])
    _mean, _rng, tov, bov = register_bands(inner, treble, bass)
    assert bov == 1 and tov == 0


def check_register_bands_empty_inner_is_all_zero() -> None:
    assert register_bands([], _stream([72]), _stream([48])) == (0.0, 0, 0, 0)


# ---- running_currency (sec 1.3 recessive prominence) ------------------------------


def check_running_currency_a_receding_inner_carries_no_fastest_motion() -> None:
    """An inner in quarters under a 16th-note surface: 0 share at the piece's finest, and its
    own finest value is the quarter -- the recede signal."""
    inner = _stream([60, 62, 64], duration=_QUARTER)
    share, own_min = running_currency(inner, _16TH)
    assert share == 0.0 and own_min == _QUARTER


def check_running_currency_a_chattering_inner_scores_full_share() -> None:
    inner = _stream([60, 62, 64], duration=_16TH)
    share, own_min = running_currency(inner, _16TH)
    assert share == 1.0 and own_min == _16TH


def check_running_currency_empty_is_zero() -> None:
    assert running_currency([], _16TH) == (0.0, 0.0)


# ---- tacet_profile (sec 1.2 / sec 4.3 presence) --------------------------------------


def check_tacet_profile_a_continuous_inner_has_no_interior_rest() -> None:
    voice = [_row(60, bar=b) for b in (1, 2, 3, 4)]
    assert tacet_profile(voice) == (1, 4, 0)


def check_tacet_profile_counts_an_interior_silent_bar() -> None:
    """Bars 1, 2, 4 sound and bar 3 is silent -- one interior tacet bar (the inner voice
    drops out and re-enters)."""
    voice = [_row(60, bar=b) for b in (1, 2, 4)]
    assert tacet_profile(voice) == (1, 4, 1)


def check_tacet_profile_excludes_leading_and_trailing_silence() -> None:
    """Entry is the first sounding bar, exit the last -- silence before bar 3 or after bar 5
    is the voice's SPAN, not an interior rest, so it is not counted."""
    voice = [_row(60, bar=b) for b in (3, 4, 5)]
    assert tacet_profile(voice) == (3, 5, 0)


def check_tacet_profile_empty_is_zero() -> None:
    assert tacet_profile([]) == (0, 0, 0)
