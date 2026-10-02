"""Fill 2's spun line families (planner/spun_line_families.py; docs/Tier3_Design/figure_memory.md S4.1, S4.3, S6).

- Every spun family has exactly one walk: the peer, the held support and the leaping bass are kernel adapters; the
  suspension and the shadow are FIXED window steps (the shadow's `shadow_ordered` seats the sixth by a state-held
  shift, so it ranks no candidate list -- it is no adapter).
- G over each adapter, one window, walks every onset of the window and takes there the first candidate in the
  family's order that the family's veto passes.
- The adapter's veto is the family's own D013 over the window, seeded with the window's two tails in every family
  (S4.2 change 3): a parallel octave straddling the seam is vetoed, and the same window without its seeds lets it
  through (must-reject: an unseeded veto).
- The protection keys: c1 in the dissonance form (a minor second never stands in for a major seventh), c2 against
  every runner note under the note, the lane, the owed root's octave at a pinned onset only, and the safety prefix
  cut per row (the peer's pinned / change / strong / weak rows; the leaping bass's `move` an edge key).
- A window's place names its chord's seventh, or none on a triad.
- MUST-REJECT (the wave-A review's item): every non-dialogue family refuses a window carrying the peer's rhythm --
  the held support (`support_start`, its own state since M1h), the leaping bass (`held_start`), the shadow and the
  suspension.
"""
from fractions import Fraction

import pytest

from common.constants_figuration import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
    SPUN_FIGURE_FAMILIES,
)
from common.domain import Note, RootPin
from common.testing.dto_builders import a_grid, a_slot
from planner.line_kernel import greedy_line
from planner.spun_line_families import SpunAdapter, window_place
from realizer.spun_parallel import shadow_start
from realizer.spun_request import PeerWindow, SpunWindow
from realizer.spun_support import HeldState, held_start, support_start
from realizer.spun_suspension import spin_bar_suspension
from register.skeleton import key_pos_midi
from tests.spun_window_fixture import a_spun_window, an_onset, fixture_families

_PM = key_pos_midi("C")
_RATES_44: tuple[float, ...] = (
    0.87, 0.13, 0.43, 0.19, 0.71, 0.13, 0.47, 0.16, 0.75, 0.13, 0.42, 0.17, 0.71, 0.14, 0.45, 0.17)
_SIXTEENTH: Fraction = Fraction(1, 16)
# A C-major figure in the fifth octave, one bar of sixteenths: up the triad and back.
_FIGURE: tuple[tuple[Fraction, Fraction, int, int], ...] = tuple(
    (i * _SIXTEENTH, _SIXTEENTH, m, g) for i, (m, g) in enumerate(
        [(72, 1), (76, 3), (79, 5), (84, 1), (79, 5), (76, 3), (72, 1), (76, 3)] * 2))
_PIN: RootPin = RootPin(voice=1, onset=Fraction(0), root_pc=0)


def _pos(midi: int) -> int:
    return next(p for p in range(0, 70) if _PM(p) == midi)


def _window(*, peer: bool = False, **over: object) -> SpunWindow:
    return a_spun_window(runner_notes=_FIGURE, base_pos=_pos(48), compass=(36, 70), chord_pcs=frozenset({0, 4, 7}),
                         peer=PeerWindow(pattern=tuple(range(16)), rates=_RATES_44, approach=None) if peer else None,
                         root_pin=_PIN, **over)


def _walks() -> dict[str, object]:
    return fixture_families(grid=a_grid())


def check_every_spun_family_has_one_walk() -> None:
    walks = _walks()
    assert set(walks) == SPUN_FIGURE_FAMILIES
    assert {f for f, w in walks.items() if isinstance(w, SpunAdapter)} == {
        FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_LEAPBASS}
    assert not isinstance(walks[FIGURE_FAMILY_SUSPENSION], SpunAdapter)
    assert not isinstance(walks[FIGURE_FAMILY_PARALLEL], SpunAdapter)


@pytest.mark.parametrize("family", [FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_LEAPBASS])
def check_g_over_an_adapter_takes_the_first_unvetoed_candidate_at_every_onset(family: str) -> None:
    """G walks every onset the family's own onsets name, and at each takes its order's first candidate the veto
    passes (each ranked ahead of it vetoed against the notes G took before)."""
    adapter = _walks()[family]
    window = _window(peer=family == FIGURE_FAMILY_DIALOGUE)
    layers = greedy_line(adapter=adapter, windows=[window])
    assert len(layers) > 1 and tuple(lay.place.onset for lay in layers) == adapter.onsets(window=window)
    for k, lay in enumerate(layers):
        picks = tuple((done.onset, done.pick) for done in layers[:k])
        ranked = adapter.ordered(onset=lay.onset, state=lay.state)
        assert ranked[lay.rank] == lay.pick and not adapter.vetoed(onset=lay.onset, picks=picks, pos=lay.pick)
        assert all(adapter.vetoed(onset=lay.onset, picks=picks, pos=pos) for pos in ranked[:lay.rank]), (family, k)


def _seam_window(*, seeded: bool) -> SpunWindow:
    """Bar 2's figure opens on C5; D5 over D4 closes bar 1, so C4 at the barline is a parallel octave across the seam
    -- where the window carries the two tails (its seeds)."""
    seam = (Note(pitch=74, onset=Fraction(15, 16), duration=_SIXTEENTH, voice=0, degree=2),
            Note(pitch=62, onset=Fraction(15, 16), duration=_SIXTEENTH, voice=1, degree=2))
    shifted = tuple((o + 1, d, m, g) for o, d, m, g in _FIGURE)
    return a_spun_window(runner_notes=shifted, base_pos=_pos(48), compass=(36, 70), bounds=(Fraction(1), Fraction(2)),
                         prev_runner=seam[:1] if seeded else (), prev_second=seam[1:] if seeded else (), key=(2, 0))


@pytest.mark.parametrize("family", [FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_LEAPBASS])
def check_every_familys_veto_reads_the_seam_seeds(family: str) -> None:
    """The seam-straddling octave (C4) is vetoed and a clean sixth (A3) is not; must-reject: the same window with no
    seeds lets the octave through, so the veto is the seeded one."""
    adapter = fixture_families(grid=a_grid(slots=(a_slot(end=Fraction(2)),)))[family]
    onset = an_onset(window=_seam_window(seeded=True), fig_midi=72)
    assert adapter.vetoed(onset=onset, picks=(), pos=_pos(60))
    assert not adapter.vetoed(onset=onset, picks=(), pos=_pos(57))
    bare = an_onset(window=_seam_window(seeded=False), fig_midi=72)
    assert not adapter.vetoed(onset=bare, picks=(), pos=_pos(60))


def _names(marks: tuple) -> list[str]:
    return [m.name for m in marks]


def check_the_attack_key_is_the_dissonance_form() -> None:
    adapter = _walks()[FIGURE_FAMILY_GESTURE]
    onset = an_onset(window=_window(), fig_midi=72)
    marks = {midi: adapter.free_marks(onset=onset, pos=_pos(midi))[0] for midi in (59, 60, 64, 62)}
    assert all(m.name == "attack" for m in marks.values())
    assert (marks[64].level, marks[60].level) == (0, 0)                          # a sixth, an octave: consonant
    assert (marks[59].level, marks[59].form) == (1, 1)                           # B3 under C5: a minor ninth
    assert (marks[62].level, marks[62].form) == (1, 10)                          # D4 under C5: a minor seventh


def check_the_held_keys_read_every_runner_note_under_the_note() -> None:
    adapter = _walks()[FIGURE_FAMILY_GESTURE]
    whole = an_onset(window=_window(), fig_midi=72)
    assert _names(adapter.free_marks(onset=whole, pos=_pos(48))).count("held") == len(_FIGURE)


def check_the_lane_key_marks_a_note_outside_the_planned_lane() -> None:
    adapter = _walks()[FIGURE_FAMILY_GESTURE]
    onset = an_onset(window=_window(lane=(45, 55)), fig_midi=72)
    lane = {midi: next(m for m in adapter.free_marks(onset=onset, pos=_pos(midi)) if m.name == "lane").level
            for midi in (48, 57)}
    assert lane == {48: 0, 57: 1}


def check_the_root_key_is_the_owed_root_octave_at_a_pinned_onset_only() -> None:
    adapter = _walks()[FIGURE_FAMILY_GESTURE]
    pinned = an_onset(window=_window(), fig_midi=76, states_root=True)
    roots = {midi: [m for m in adapter.free_marks(onset=pinned, pos=_pos(midi)) if m.name == "root"]
             for midi in (36, 48, 52)}
    assert [(m.level, m.form) for m in roots[48]] == [(0, 0)] and [(m.level, m.form) for m in roots[36]] == [(0, -1)]
    assert [(m.level, m.form) for m in roots[52]] == [(1, 0)]
    free = an_onset(window=_window(), fig_midi=76)
    assert "root" not in _names(adapter.free_marks(onset=free, pos=_pos(48)))


@pytest.mark.parametrize("flags, free, edge", [
    ({"states_root": True}, 3, 1), ({"change_pcs": frozenset({0, 4, 7})}, 3, 2), ({"strong": True}, 3, 1),
    ({"strong": False}, 2, 2)], ids=["pinned", "change", "strong", "weak"])
def check_the_peer_prefix_is_cut_at_its_row(flags: dict, free: int, edge: int) -> None:
    adapter = _walks()[FIGURE_FAMILY_DIALOGUE]
    onset = an_onset(window=_window(peer=True), fig_midi=72, **flags)
    state = adapter.start(window=onset.window, state=None)
    assert _names(adapter.free_marks(onset=onset, pos=_pos(48))).count("prefix") == free
    assert _names(adapter.edge_marks(onset=onset, state=state, pos=_pos(48))) == ["prefix"] * edge


def check_the_leaping_bass_reads_its_move_on_the_edge() -> None:
    adapter = _walks()[FIGURE_FAMILY_LEAPBASS]
    onset = an_onset(window=_window(), fig_midi=72)
    assert _names(adapter.free_marks(onset=onset, pos=_pos(48))).count("prefix") == 4
    moves = [adapter.edge_marks(onset=onset, state=HeldState(prev_pos=_pos(48)), pos=_pos(m))[0].level
             for m in (55, 50, 48)]
    assert moves == [0, 1, 3]                     # a leap in the octave, a step, a repeat (spun_leapbass._move_class)
    assert adapter.edge_marks(onset=onset, state=HeldState(prev_pos=None), pos=_pos(48))[0].level == 0


def check_a_window_place_names_the_seventh() -> None:
    window = _window()
    dominant = a_grid(slots=(a_slot(root_pc=7, chord_pcs=frozenset({7, 11, 2, 5})),))
    assert window_place(window=window, grid=dominant, onset=Fraction(0), end=Fraction(1, 4)).seventh == 5
    assert window_place(window=window, grid=a_grid(), onset=Fraction(0), end=Fraction(1, 4)).seventh is None


@pytest.mark.parametrize("start", [
    lambda w: support_start(w, None), lambda w: held_start(w, None), lambda w: shadow_start(w, None),
    lambda w: spin_bar_suspension(w, HeldState(None))],
    ids=["support", "leapbass", "shadow", "suspension"])
def check_a_non_dialogue_family_refuses_a_peer_window(start: object) -> None:
    with pytest.raises(AssertionError, match="handed the moving peer's rhythm"):
        start(_window(peer=True))
