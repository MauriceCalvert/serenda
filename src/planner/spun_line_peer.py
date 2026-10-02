"""The moving PEER as fill 2 reads it once its span is SOLVED (stage M1w, the design C's S5, C3's S2.2, S8, S17;
figure_memory.md S4.3): the line kernel's adapter over the peer's per-onset functions, its order the solved note
first.

- **Candidates**: the peer's own (`spun_peer_rank.peer_candidates`) under the APEX CAP
  (`spun_line_tiers.capped_candidates`) -- one set for G, the solve and L.
- **Order** (`solved_order`): the span's solved note first; the rest by `local_key` under L's own previous note, so
  L's departures rank by `(clear, rub, off-chord, tier, repeat, cons, step, seat)` -- objective tier 3's ordinal. G's
  seeded D013 veto still walks past a solved note it refuses; at the gate the walk takes every solved note.
- **State**: the previous position only (`LineState`).
- **L's prefix per row** (state-free | edge): pinned `cons, clear, root | tier` (today's peer key, untouched);
  skeleton (strong, change) `clear, rub, chord, cons | tier, repeat, hidden` -- the change row's edge led by today's
  `tritone` (`spun_peer_change`: Bach never leaps a tritone into a change); fill `clear, rub | tier, repeat, hidden`.
  Every key protects a Bob- or law-named fault (design B's rule).
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from functools import partial

from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicGrid
from common.domain_register import RegisterFrame
from planner.spun_line_facts import ROW_CHANGE, ROW_PINNED, ROW_WEAK, row_of
from planner.spun_line_families import Prefix, SpunAdapter, _peer_prefix
from planner.spun_line_gates import capped_candidates
from planner.spun_line_profile import TURN_EVERY, LineProfile, no_contour
from planner.spun_line_tiers import PEER_MAX_STEP, sign
from realizer.spun_dialogue import _window_onsets
from realizer.spun_peer_rank import PeerState, _peer_key
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import _consonance_rank, clears_the_figure, sustained_onset

# A melodic augmented fourth / diminished fifth (`spun_peer_change`'s first key).
_TRITONE: int = 6
# The span-start reading of a pinned onset: no previous note, no direction, no owed quality tone.
_FRESH: PeerState = PeerState(prev_pos=None, prev_dir=0, want=frozenset())


@dataclass(frozen=True)
class LineState:
    """A solved line's walk state: the previous position (None at the span's first onset)."""
    prev_pos: int | None


def line_start(window: SpunWindow, prev_pos: int | None) -> LineState:
    return LineState(prev_pos=prev_pos)


def line_advance(state: LineState, onset: SpunOnset, pos: int) -> LineState:
    return LineState(prev_pos=pos)


def pinned_pick(onset: SpunOnset, *, frame: RegisterFrame) -> int:
    """A pinned onset's note: today's pinned key read at the span-start reading (the seat as the previous note) --
    the plan's root at the plan's octave, a pure function of the plan (C S2.1)."""
    base: int = onset.window.seat.base_pos
    return min(capped_candidates(onset, frame=frame), key=lambda p: _peer_key(pos=p, onset=onset, state=_FRESH, prev=base))


def local_key(onset: SpunOnset, prev_pos: int | None, pos: int) -> tuple[int, ...]:
    """L's order among the candidates after the solved note (module docstring)."""
    window = onset.window
    midi: int = window.seat.pos_midi(pos)
    clear: int = int(not clears_the_figure(midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above))
    rub: int = int(midi % PIECE_OCTAVE_SEMITONES in onset.rub_pcs)  # lawcheck: L028 midi -> pitch class
    nct: int = int(midi % PIECE_OCTAVE_SEMITONES not in window.chord.chord_pcs)  # lawcheck: L028 midi -> pitch class
    step: int = 0 if prev_pos is None else abs(pos - prev_pos)
    return (clear, rub, nct, int(step > PEER_MAX_STEP), int(prev_pos is not None and pos == prev_pos),
            _consonance_rank(onset.fig_midi - midi), step, abs(pos - window.seat.base_pos), pos)


def solved_order(onset: SpunOnset, state: LineState, *, picks: Mapping[Fraction, int], frame: RegisterFrame) -> list[int]:
    """The solved note first, the rest by `local_key` (module docstring)."""
    planned: int = picks[onset.onset]
    rest = sorted((p for p in capped_candidates(onset, frame=frame) if p != planned),
                  key=lambda p: local_key(onset, state.prev_pos, p))
    return [planned, *rest]


def skeleton_prefix(onset: SpunOnset, state: LineState, pos: int, *, skeleton: bool, tritone: bool) -> Prefix:
    """The solved line's prefix at a skeleton or fill onset (module docstring); *tritone* leads a change row's edge
    with the melodic tritone (the peer's, never the bass's)."""
    window = onset.window
    midi: int = window.seat.pos_midi(pos)
    prev: int | None = state.prev_pos
    clear: int = int(not clears_the_figure(midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above))
    rub: int = int(midi % PIECE_OCTAVE_SEMITONES in onset.rub_pcs)  # lawcheck: L028 midi -> pitch class
    move: int = 0 if prev is None else sign(pos - prev)
    edge: tuple[int, ...] = (int(prev is not None and abs(pos - prev) > PEER_MAX_STEP), int(prev is not None and pos == prev),
                             int(abs(onset.fig_midi - midi) % PIECE_OCTAVE_SEMITONES in PIECE_PERFECT_SEMITONE_CLASSES  # lawcheck: L028 interval class
                                 and move != 0 and move == onset.fig_dir))
    if tritone and row_of(onset) == ROW_CHANGE:
        leap: int = 0 if prev is None else abs(midi - window.seat.pos_midi(prev))
        edge = (int(leap % PIECE_OCTAVE_SEMITONES == _TRITONE), *edge)  # lawcheck: L028 interval class
    if not skeleton:
        return (clear, rub), edge
    nct: int = int(midi % PIECE_OCTAVE_SEMITONES not in window.chord.chord_pcs)  # lawcheck: L028 midi -> pitch class
    return (clear, rub, nct, _consonance_rank(onset.fig_midi - midi)), edge


def solved_prefix(onset: SpunOnset, state: LineState, pos: int) -> Prefix:
    """The peer's prefix: the pinned row today's (`spun_line_families._peer_prefix`), the others the solved line's."""
    row: str = row_of(onset)
    if row == ROW_PINNED:
        return _peer_prefix(onset, PeerState(prev_pos=state.prev_pos, prev_dir=0, want=frozenset()), pos)
    return skeleton_prefix(onset, state, pos, skeleton=row != ROW_WEAK, tritone=True)


def peer_adapter(*, grid: HarmonicGrid, frame: RegisterFrame) -> SpunAdapter:
    """The moving peer's adapter before its span is solved: its order is bound per span (`with_picks`)."""
    return SpunAdapter(onsets_of=_window_onsets, onset_at=sustained_onset,
                       cands=partial(capped_candidates, frame=frame), order=_unsolved, begin=line_start,
                       step=line_advance, prefix=solved_prefix, neutral=LineState(prev_pos=None), seeded=True, grid=grid,
                       profile=peer_profile(frame=frame))


def peer_profile(*, frame: RegisterFrame) -> LineProfile:
    """The solved peer's line profile: M1w's non-bass branch, restated (`planner.spun_line_profile`)."""
    return LineProfile(name="peer", pinned=partial(pinned_pick, frame=frame), drawn=no_contour,
                       binder=partial(solved_order, frame=frame), max_step=PEER_MAX_STEP, compound=True, octave_carry=True, turn=TURN_EVERY,
                       tritone_change=True, tritone_every=False, tritone_seam=True, floor=False, lane=True, attack=False,
                       rocks=False, chordal_free=False)


def _unsolved(onset: SpunOnset, state: LineState) -> list[int]:
    raise AssertionError(f"window {onset.window.key}: the peer is walked only after its span is solved -- "
                         f"spun_line_chain binds the solved order (with_picks) before span_line")
