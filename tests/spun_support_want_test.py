"""The held support's QUALITY WANT (M1h; docs/Tier3_Design/figure_memory.md S8.6, S9 item 7).

The held support (`realizer.spun_support`) wants the window's quality tones (7th, dim/aug 5th) its planned figure does
not sound, and a tone it states leaves the want: the moving peer's rule and the suspension's plain path's, read from
their one home `spun_request.unstated_quality` (L017). The want is the support key's FOURTH term, under the pinned
root, consonance and clearance; the leaping bass keeps its own rule
-- the window's FULL quality set -- in its own `HeldState`.

- The want is the unstated set: {F} over a vii-dim whose figure sounds B and D, empty where the figure sounds F, empty
  on a triad. Must-reject: today's empty forward; the leaping bass's full set.
- A stated tone leaves the want, and only that tone. Must-reject: an advance that keeps it (the second strike
  re-chases and doubles the tendency tone); one that clears the want wholesale.
- The order reaches for the want. Must-reject: an order that forwards an empty want (the pre-M1h `support_ordered`).
- The want ranks under the prefix: the key's first three terms and a pinned root are the same under any want.
  Must-reject: the want moved above the pinned root, consonance or clearance.
- The leaping bass keeps the full set, in a `HeldState` of one field. Must-reject: `unstated_quality` routed into
  `leap_ordered`; a want in `HeldState`.
- The want has one home: the peer's, the held support's and `unstated_quality` agree on a dialogue- and a
  held-bound copy of one window. Must-reject: a copy that reads the seam seeds, or the full set.

The window is the clearance test's vii-dim (`spun_support_clearance_test.check_the_support_states_the_missed_dim_fifth_
over_the_root`): B-dim seated at B4 (position 34, MIDI 71) under a figure whose lowest note is D6 (86), where F and B
are equally consonant and both clear the figure, so only the want separates them.
"""
from dataclasses import fields, replace
from fractions import Fraction


from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_LEAPBASS
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import Note, RootPin
from common.domain_line_plan import RawNote
from planner.spun_line_families import SpunAdapter
from tests.spun_window_fixture import fixture_families
from realizer.spun_leapbass import leap_ordered
from realizer.spun_peer import peer_start
from realizer.spun_request import PeerWindow, SpunWindow, unstated_quality
from realizer.spun_support import (
    HeldState,
    SupportState,
    support_advance,
    support_candidates,
    support_key,
    support_ordered,
    support_start,
)
from realizer.spun_vertical import _consonance_rank, clears_the_figure
from register.skeleton import key_pos_midi
from theory.chord_spelling import quality_tone_pcs
from tests.spun_window_fixture import a_spun_window, an_onset

_PM = key_pos_midi("C")
_Q: Fraction = Fraction(1, 4)
# Pitch classes of the vii-dim (B D F) and of its half-diminished seventh's A.
_B, _D, _F, _A = 11, 2, 5, 9
_VII: frozenset[int] = frozenset({_B, _D, _F})
_HALF_DIM: frozenset[int] = frozenset({_B, _D, _F, _A})
_C_MAJOR: frozenset[int] = frozenset({0, 4, 7})
# The figure's degrees in the C-major frame, by pitch class (a RawNote's fourth field).
_DEGREE: dict[int, int] = {_D: 2, _F: 4, _A: 6, _B: 7}
# The support's root seat (B4) and the figure note sounding at its strikes (D6, the figure's lowest note).
_BASE: int = 34
_FIG: int = 86
_COMPASS: tuple[int, int] = (53, 89)
# Positions over the seat, named by their pitch: F4, D5, F5 and B4.
_F4, _D5, _F5, _B4 = 31, 36, 38, 34


def _pc(pos: int) -> int:
    """A support position's pitch class."""
    return _PM(pos) % PIECE_OCTAVE_SEMITONES


def _is_root(pos: int) -> bool:
    """Whether a support position is a diatonic octave of the root seat."""
    return (pos - _BASE) % DIATONIC_DEGREE_COUNT == 0


def _figure(*midis: int, start: Fraction = Fraction(0)) -> tuple[RawNote, ...]:
    """One quarter per pitch from *start*, the figure above the support."""
    return tuple((start + i * _Q, _Q, m, _DEGREE[m % PIECE_OCTAVE_SEMITONES]) for i, m in enumerate(midis))


def _window(*, figure: tuple[RawNote, ...], chord: frozenset[int] = _VII, root_pc: int = _B,
            **over: object) -> SpunWindow:
    """The window under *figure*: *chord* rooted at *root_pc*, its quality tones the chord's own
    (`theory.chord_spelling.quality_tone_pcs`), the support seated at B4 below the figure."""
    return a_spun_window(runner_notes=figure, base_pos=_BASE, compass=_COMPASS, chord_pcs=chord,
                         quality_pcs=quality_tone_pcs(chord_pcs=chord, root_pc=root_pc), **over)


# The figure sounds B and D but not the diminished fifth F; and the same bar with F sounded by the figure itself.
_UNSTATED: tuple[RawNote, ...] = _figure(86, 95, 86, 95)
_STATED: tuple[RawNote, ...] = _figure(86, 89, 95, 89)


def _gesture() -> SpunAdapter:
    adapter = fixture_families()[FIGURE_FAMILY_GESTURE]
    assert isinstance(adapter, SpunAdapter)
    return adapter


def check_the_fixture_separates_f_from_b_by_the_want_alone() -> None:
    """The window is the one the checks below read: pc F at F4/F5, the root B at B4, and F and B equally consonant
    against the figure's D6 and both clear of it -- so only the want can rank F over the root."""
    assert quality_tone_pcs(chord_pcs=_VII, root_pc=_B) == frozenset({_F})
    assert quality_tone_pcs(chord_pcs=_HALF_DIM, root_pc=_B) == frozenset({_F, _A})
    assert (_PM(_F4), _PM(_D5), _PM(_F5), _PM(_B4)) == (65, 74, 77, 71)
    for midi in (_PM(_F4), _PM(_F5), _PM(_B4)):
        assert _consonance_rank(_FIG - midi) == 0, f"{midi} must be an imperfect consonance under D6"
        assert clears_the_figure(midi=midi, clear_midi=_FIG, fig_is_upper=True), f"{midi} must clear the figure"


def check_the_support_wants_the_unstated_quality_tones() -> None:
    """{F} where the figure sounds only B and D; empty where it sounds F itself; empty on a triad -- through
    `support_start` and through the gesture adapter's own `start` (fill 2's)."""
    gesture = _gesture()
    cases = ((_window(figure=_UNSTATED), frozenset({_F})),
             (_window(figure=_STATED), frozenset()),
             (_window(figure=_figure(86, 95, 86, 95), chord=_C_MAJOR, root_pc=0), frozenset()))
    for window, want in cases:
        assert support_start(window, None) == SupportState(prev_pos=None, want=want), (window.runner_notes, want)
        assert gesture.start(window=window, state=None) == SupportState(prev_pos=None, want=want)
    assert support_start(_window(figure=_UNSTATED), _F4) == SupportState(prev_pos=_F4, want=frozenset({_F})), (
        "the previous strike threads in from the span's previous window")


def check_a_stated_tone_leaves_the_want() -> None:
    """After the support states F (in any octave) the want is empty; after it states D the want is still {F}."""
    window = _window(figure=_UNSTATED)
    onset = an_onset(window=window, fig_midi=_FIG)
    state = support_start(window, None)
    assert support_advance(state, onset, _F5) == SupportState(prev_pos=_F5, want=frozenset())
    assert support_advance(state, onset, _F4) == SupportState(prev_pos=_F4, want=frozenset())
    assert support_advance(state, onset, _D5) == SupportState(prev_pos=_D5, want=frozenset({_F}))


def check_the_support_order_reaches_for_the_want() -> None:
    """With F still wanted the support's first choice sounds F; with no want, the root. The want re-ranks and never
    filters: both orders hold every candidate."""
    onset = an_onset(window=_window(figure=_UNSTATED), fig_midi=_FIG)
    wanting: list[int] = support_ordered(onset, SupportState(prev_pos=None, want=frozenset({_F})))
    plain: list[int] = support_ordered(onset, SupportState(prev_pos=None, want=frozenset()))
    assert _pc(wanting[0]) == _F, (
        f"the support must reach for the unstated F; it ranked {[_PM(p) for p in wanting[:4]]} first")
    assert _is_root(plain[0]), "with no want the support prefers the root"
    assert sorted(wanting) == sorted(plain) == sorted(support_candidates(onset))


def check_the_want_ranks_under_the_prefix() -> None:
    """The want ranks under the prefix: the key's first three terms (root owed, consonance, clearance) are the same
    under any want for every candidate; and at a pinned onset owing the root, the root still ranks first."""
    window = _window(figure=_UNSTATED, root_pin=RootPin(voice=1, onset=Fraction(0), root_pc=_B))
    free = an_onset(window=window, fig_midi=_FIG)
    pinned = an_onset(window=window, fig_midi=_FIG, states_root=True)
    want: frozenset[int] = frozenset({_F})
    for onset in (free, pinned):
        for pos in support_candidates(onset):
            assert (support_key(onset=onset, pos=pos, target=_BASE, want=want)[:3]
                    == support_key(onset=onset, pos=pos, target=_BASE, want=frozenset())[:3]), (pos, onset.states_root)
    ranked: list[int] = support_ordered(pinned, SupportState(prev_pos=None, want=want))
    assert _is_root(ranked[0]), f"the pinned root outranks the want; {_PM(ranked[0])} ranked first"


def check_the_leaping_bass_keeps_the_full_set() -> None:
    """Where the figure sounds F, the unstated set is empty -- and the leaping bass still strikes F first, by the
    window's full quality set; its state is a `HeldState` that holds the previous strike and nothing else."""
    window = _window(figure=_STATED)
    assert unstated_quality(window) == frozenset()
    leap = fixture_families()[FIGURE_FAMILY_LEAPBASS]
    assert isinstance(leap, SpunAdapter)
    state = leap.start(window=window, state=None)
    assert type(state) is HeldState
    assert [f.name for f in fields(HeldState)] == ["prev_pos"], "the leaping bass's state holds no want"
    first: int = leap_ordered(an_onset(window=window, fig_midi=_FIG), state)[0]
    assert _pc(first) == _F, f"the leaping bass reads the full set; it struck {_PM(first)} first"


def check_the_unstated_quality_has_one_home() -> None:
    """One half-diminished window in bar 2, its figure sounding B, D and A but not F, and the previous window's figure
    closing on F6 (the seam seed): the peer's want, the held support's and `unstated_quality` are all {F} -- neither
    the full set {F, A} nor an empty set read off the seed."""
    seed = (Note(pitch=89, onset=Fraction(15, 16), duration=Fraction(1, 16), voice=0, degree=_DEGREE[_F]),)
    held = _window(figure=_figure(86, 93, 95, 93, start=Fraction(1)), chord=_HALF_DIM,
                   bounds=(Fraction(1), Fraction(2)), key=(2, 0), prev_runner=seed)
    dialogue = replace(held, peer=PeerWindow(pattern=(), rates=(), approach=None))
    assert unstated_quality(held) == unstated_quality(dialogue) == frozenset({_F})
    assert peer_start(dialogue, None).want == support_start(held, None).want == frozenset({_F})

