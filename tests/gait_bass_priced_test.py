"""The PRICED bass line (G3d.2p, `docs/Tier3_Design/scarlatti_grips/design_g3d2.md` S4.3; `gait.gait_bass_priced`,
`surface.surface_beat_bass_price`): the least-warning legal line, among those today's preference-first one.

Fixtures are hand-built 3/8 spans of 8th-note bass beats in C major under a hand-built lead, priced by the checker's
own `beat_octaves` / `metric_parallels` finders. Must-reject first: a span with no legal line raises (the dead-line
assert, as `_gait_bass_line`); a price that is negative or not an integer is refused.
"""
from __future__ import annotations

import itertools
from dataclasses import replace
from fractions import Fraction

import pytest

from gait.gait_bass import GaitBassBeat, _gait_bass_line
from gait.gait_bass_priced import priced_line
from register.skeleton import key_pos_midi
from surface.surface_beat_bass_price import warning_units

_C = key_pos_midi(key="C")
_E: Fraction = Fraction(1, 8)
_ROOT: dict[str, int] = {"I": 21, "ii": 22, "iii": 23, "IV": 24, "V": 25, "vi": 26}   # C3 = position 21


def _span(chords: tuple[str, ...], mels: tuple[int, ...], **over: object) -> list[GaitBassBeat]:
    """One moving-bass beat per 8th, the bar's first pulse a downbeat, under the lead *mels*."""
    return [GaitBassBeat(onset=k * _E, duration=_E, prev_mel_midi=mels[k - 1] if k else None, mel_midi=m,
                         bass_base_pos=_ROOT[c], target_midi=48, inst_low=36, inst_high=65, seam_mel_midi=None,
                         pos_midi=_C, require_root=False, prefer_motion=True, downbeat=k % 3 == 0, **over)
            for k, (c, m) in enumerate(zip(chords, mels))]


def _lead(mels: tuple[int, ...]) -> list[tuple[Fraction, Fraction, int, int]]:
    return [(k * _E, _E, m, 1) for k, m in enumerate(mels)]


def _total(line: list[int], price) -> int:
    state, units = (None, None), 0
    for k, p in enumerate(line):
        units += price(k, state, p)
        state = (state[1], p)
    return units


def check_a_span_with_no_legal_line_is_refused() -> None:
    """MUST-REJECT: a lead below the bass compass leaves no chord tone under it -- the dead-line assert, never a
    degraded line (L021)."""
    beats = _span(("I", "I"), (72, 72))
    beats[1] = replace(beats[1], mel_midi=35)
    with pytest.raises(AssertionError, match="no legal gait bass line"):
        priced_line(beats=beats, price=lambda k, s, p: 0)


@pytest.mark.parametrize("bad", [-1, 0.5])
def check_a_price_that_is_no_count_is_refused(bad: object) -> None:
    """MUST-REJECT: a note's price counts warning arrivals: a negative or fractional one is a broken price."""
    with pytest.raises(AssertionError, match="must count warning arrivals"):
        priced_line(beats=_span(("I", "V"), (72, 74)), price=lambda k, s, p: bad)


def check_today_s_beat_octave_yields_to_the_legal_line_that_makes_none() -> None:
    """V then iii under G5 -> E5: today's line G2 -> E3 (the nearest move) strikes octaves on two consecutive 8ths by
    contrary motion -- `beat_octaves` (W4), which the gait's similar-perfects veto does not see; the priced line takes
    G3 (a sixth under E5), whose span total is 0."""
    mels = (79, 76)
    beats = _span(("V", "iii"), mels)
    price = warning_units(lead=_lead(mels), beats=beats, metre=(3, 8))
    today = _gait_bass_line(beats=beats)
    assert [_C(p) for p in today] == [43, 52] and _total(today, price) == 1
    line = priced_line(beats=beats, price=price)
    assert [_C(p) for p in line] == [43, 55] and _total(line, price) == 0


def _live(chords: tuple[str, ...], mels: tuple[int, ...]) -> list[GaitBassBeat] | None:
    """The span, or None when it has no legal line at all (a fixture that dies is no test of the price)."""
    beats = _span(chords, mels)
    try:
        _gait_bass_line(beats=beats)
    except AssertionError:
        return None
    return beats


_SPANS = [s for s in (_live(c, m) for c, m in itertools.product(
    itertools.product(("I", "ii", "IV", "V", "vi"), repeat=3), [(72, 74, 76), (79, 77, 76), (76, 72, 74)]))
    if s is not None]


def check_a_price_of_zero_returns_today_s_line() -> None:
    """With nothing priced, every candidate ties and today's order picks: the line is `_gait_bass_line`'s byte for byte
    (the legality and the reach sets are its own), on every live span of the sweep."""
    assert len(_SPANS) >= 100
    assert all(priced_line(beats=b, price=lambda k, s, p: 0) == _gait_bass_line(beats=b) for b in _SPANS)


def check_an_unavoidable_warning_is_taken_once_not_refused() -> None:
    """A price charging every position of beat 1 a unit leaves no warning-free line: the line is still drawn, at the
    least total (1), in today's order -- a cost, never a veto."""
    beats = _span(("I", "V", "I"), (72, 74, 76))
    price = lambda k, s, p: 1 if k == 1 else 0                      # noqa: E731 -- a fixture price
    line = priced_line(beats=beats, price=price)
    assert line == _gait_bass_line(beats=beats) and _total(line, price) == 1


def check_the_priced_line_is_never_worse_than_today_s() -> None:
    """Over the sweep, the priced total never exceeds today's, and it is today's line wherever today's is already
    least (the improving case is the beat-octave test above)."""
    for beats in _SPANS:
        price = warning_units(lead=_lead(tuple(b.mel_midi for b in beats)), beats=beats, metre=(3, 8))
        today, line = _gait_bass_line(beats=beats), priced_line(beats=beats, price=price)
        assert _total(line, price) <= _total(today, price)
        assert _total(line, price) < _total(today, price) or line == today


def check_the_compass_is_the_spelled_pitch() -> None:
    """MUST REJECT the natural pitch's compass (Gm/8, P1: an F at the compass top spelled F# under V, MIDI 66 over a
    top of 65): a candidate the speller RAISES is tested at its raised pitch. ii in C at the top: F4 (65) is legal as
    written and refused once its slot raises F."""
    from gait.gait_bass import _gait_bass_candidates
    beat = _span(("ii",), (77,))[0]
    plain = [_C(p) for p in _gait_bass_candidates(beat=beat, prev_pos=None, prev_bass_midi=None)]
    raised = [_C(p) for p in _gait_bass_candidates(beat=replace(beat, raised_pcs=frozenset({5})), prev_pos=None,
                                                   prev_bass_midi=None)]
    assert 65 in plain and 65 not in raised and set(raised) == set(plain) - {65}


def check_a_rooted_beat_plants_its_root_through_the_seam() -> None:
    """An authentic close's dominant (surface_beat_bass: the pulse before a downbeat arrival) is ROOTED: only the
    chord's root, and the span-close seam force -- a parallel guard, a cost -- yields to it. Must reject the third
    (the leading tone in the bass doubled the right hand's 7 -> 1, beat octaves into every arrival)."""
    from gait.gait_bass import _gait_bass_candidates
    beat = replace(_span(("V",), (74,))[0], seam_mel_midi=74)   # D5 over G: the root is a fifth below, a perfect
    free = {_C(p) % 12 for p in _gait_bass_candidates(beat=beat, prev_pos=None, prev_bass_midi=None)}
    rooted = {_C(p) % 12 for p in _gait_bass_candidates(beat=replace(beat, require_root=True), prev_pos=None,
                                                        prev_bass_midi=None)}
    assert 7 not in free and rooted == {7}


def check_a_terminal_condition_restricts_the_whole_priced_path() -> None:
    beats = _span(("V", "iii"), (79, 76))
    line = priced_line(beats=beats, price=lambda k, s, p: 0,
                       terminal=lambda state: state == (18, 25))
    assert line == [18, 25]
    assert priced_line(beats=beats, price=lambda k, s, p: 0,
                       terminal=lambda state: False) is None
