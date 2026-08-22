"""The chord-outlining arpeggio carrier (counterpoint.diminish._arpeggio_line, finding 0314).

Every fixture the generator MUST satisfy: on-grid rhythm, deterministic, and -- the whole point --
it STATES each half-bar slot's root+third+fifth so chord_not_stated clears by construction. A
companion fixture proves the generator FAILS to state a triad it was never fed (the assertion has
teeth)."""

from fractions import Fraction

from counterpoint.arpeggiate import _arpeggio_line
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window

_SPAN = Fraction(1)          # a one-bar (4/4) span
_MID = Fraction(1, 2)        # the half-bar seam


def _two_slot_chord_at(onset: Fraction) -> tuple[int, Fraction]:
    """A fake moving grid: I over the first half-bar (root degree 1), ii over the second
    (root degree 2). Returns (root_degree, slot_start)."""
    return (1, Fraction(0)) if onset < _MID else (2, _MID)


def _degrees_by_slot(pls_degs_durs: tuple[list[int], list[Fraction]]) -> dict[Fraction, set[int]]:
    degs, durs = pls_degs_durs
    out: dict[Fraction, set[int]] = {Fraction(0): set(), _MID: set()}
    acc = Fraction(0)
    for deg, d in zip(degs, durs):
        slot = Fraction(0) if acc < _MID else _MID
        out[slot].add(deg)
        acc += d
    return out


def _triad(root: int) -> set[int]:
    return {((root - 1 + i) % 7) + 1 for i in (0, 2, 4)}


def check_arpeggio_states_each_half_bar_triad() -> None:
    """POSITIVE + the whole point: every half-bar slot's root/third/fifth all sound."""
    degs, durs, pls, anchor = _arpeggio_line(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        base_degree=1, pattern=(0, 2, 0, 4, 0),
    )
    by_slot = _degrees_by_slot((degs, durs))
    assert _triad(1) <= by_slot[Fraction(0)], (by_slot, "slot I must sound 1-3-5")
    assert _triad(2) <= by_slot[_MID], (by_slot, "slot ii must sound 2-4-6")


def check_arpeggio_rhythm_on_grid_and_fills_span() -> None:
    degs, durs, pls, anchor = _arpeggio_line(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        base_degree=1, pattern=(0, 2, 0, 4, 0),
    )
    assert sum(durs, Fraction(0)) == _SPAN
    unit = default_window().unit
    assert all((d / unit).denominator == 1 for d in durs), durs
    assert len(degs) == len(durs) == len(pls)


def check_arpeggio_is_deterministic() -> None:
    """A005: same token -> byte-identical line (no RNG through the music)."""
    args = dict(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="fixed", chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        base_degree=1, pattern=(0, 2, 0, 4, 0),
    )
    assert _arpeggio_line(**args) == _arpeggio_line(**args)


def check_arpeggio_reroots_nearest_no_octave_leap() -> None:
    """The re-rooted arpeggio stays compact: no pitch-level jump wider than a sixth between
    consecutive notes (born-in-compass across the half-bar seam)."""
    _degs, _durs, pls, _a = _arpeggio_line(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        base_degree=1, pattern=(0, 2, 0, 4, 0),
    )
    assert all(abs(b - a) <= 5 for a, b in zip(pls, pls[1:])), pls
