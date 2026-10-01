"""The moving peer never rubs a semitone against the figure where another note will do (prelude_voices.md S1.0 C30).

`spun_vertical.semitone_rub_pcs` names the pitch classes a semitone off every figure note sounding while a peer
note sounds -- struck with it, or struck UNDER it while it is held, which `_fig_sounding` (the figure note at the
attack) never read -- and `spun_peer_rank.ranked_peer_positions` ranks a note on one of them below every note that is not, under
the safety keys and over the scripted window. Must-reject (E007): a bar whose peer, held a beat under a moving
figure, rubbed four times with the key removed rubs no more; an empty span is refused.
"""
from fractions import Fraction

import pytest

import realizer.spun_vertical as spun_vertical
from realizer.spun_vertical import semitone_rub_pcs
from tests.spun_peer_test import _ANY_WINDOW, _run_peer
from tests.spun_window_fixture import rank_peer

_Q = Fraction(1, 16)
_BEATS: tuple[int, ...] = (0, 4, 8, 12)   # a peer note a beat long, over four figure 16ths


def _figure(midis: list[int]) -> list[tuple[Fraction, Fraction, int, int]]:
    return [(i * _Q, _Q, m, 1) for i, m in enumerate(midis)]


# C major broken over a B -- the figure's inner strand steps under a held peer note.
_ARP_B = _figure([72, 76, 79, 76, 71, 74, 77, 74, 72, 76, 79, 76, 71, 74, 77, 74])


def _rubs(fig, notes) -> list[tuple[Fraction, int, int]]:
    """(onset, peer MIDI, figure MIDI) for every figure note sounding under a peer note a semitone class off it."""
    return [(o, m, fm) for o, d, m, _g in notes for fo, fd, fm, _f in fig
            if fo < o + d and fo + fd > o and (fm - m) % 12 in (1, 11)]


@pytest.mark.parametrize("onset, end, pcs", [
    (Fraction(0), _Q, {0: None}),
    (Fraction(0), 2 * _Q, {0: None, 4: None}),
    (_Q, 2 * _Q, {4: None}),
    (_Q / 2, _Q + _Q / 2, {0: None, 4: None}),
], ids=["one note", "two notes", "the boundary is half-open", "a note still sounding at the onset"])
def check_the_rub_pcs_are_a_semitone_off_every_figure_note_sounding_in_the_span(onset, end, pcs) -> None:
    fig = _figure([72, 76])
    want = {(p + d) % 12 for p in pcs for d in (1, 11)}
    assert semitone_rub_pcs(fig_notes=fig, onset=onset, end=end) == frozenset(want)


def check_an_empty_span_is_refused() -> None:
    with pytest.raises(AssertionError, match="empty span"):
        semitone_rub_pcs(fig_notes=_figure([72]), onset=_Q, end=_Q)


def check_a_held_peer_note_no_longer_rubs_a_figure_note_struck_under_it(monkeypatch) -> None:
    """Must-reject: with the key removed the same bar rubs four times, every one a figure note struck under the
    peer's held note; with it, none -- the peer finds its neighbour tones elsewhere."""
    run = lambda: _run_peer(_ARP_B, True, -8, Fraction(0), Fraction(1), pattern=_BEATS)
    kept = run()
    assert _rubs(_ARP_B, kept) == [], _rubs(_ARP_B, kept)
    monkeypatch.setattr(spun_vertical, "semitone_rub_pcs", lambda **_k: frozenset())
    assert len(_rubs(_ARP_B, run())) == 4, "the fixture must rub without the key"


def check_the_rub_key_never_outranks_the_safety_keys() -> None:
    """A rub on every candidate is a constant key: the ranking is unchanged, so no strong-beat consonance or
    clearance is ever traded to avoid one."""
    rank = lambda rub: rank_peer(
        fig_midi=_ARP_B[0][2], clear_midi=71, base_pos=-8, fig_is_upper=True, prev_pos=-8, fig_dir=0,
        is_strong=True, states_root=False, inst_low=0, inst_high=127, pos_midi=lambda p: 60 + p,
        window=_ANY_WINDOW, rub_pcs=rub)
    assert rank(frozenset(range(12))) == rank(frozenset())
